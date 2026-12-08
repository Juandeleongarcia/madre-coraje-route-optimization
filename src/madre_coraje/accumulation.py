"""Acumulación Gamma regularizada. No lee ni importa lecturas de sensores."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
from numpy.polynomial.legendre import leggauss
from scipy.optimize import minimize
from scipy.special import digamma, gammainc, gammaincc, gammaln, logsumexp
from scipy.stats import gamma


def temporal_features(dates) -> np.ndarray:
    """Exposición diaria conocida: dos armónicos, tendencia y vacaciones proxy."""
    d = pd.DatetimeIndex(dates)
    phase = 2*np.pi*(d.dayofyear.to_numpy()-1)/365.25
    trend = (d-pd.Timestamp('2025-01-01')).days.to_numpy()/365.25
    return np.column_stack([np.sin(phase), np.cos(phase), np.sin(2*phase),
                            np.cos(2*phase), trend, np.isin(d.month, [7, 8]).astype(float),
                            (d.month == 1).astype(float)])


def physical_mean(mean, scale, capacity):
    mean=np.asarray(mean,dtype=float); scale=np.asarray(scale,dtype=float)
    a=np.maximum(mean/scale, 1e-10)
    result=mean*gammainc(a+1,np.asarray(capacity)/scale)+np.asarray(capacity)*gammaincc(a,np.asarray(capacity)/scale)
    return np.where(mean<=0,0,np.clip(result,0,capacity))


def censored_loglik(mean, scale, capacity):
    """Cada etiqueta desbordado contribuye S(C), tenga o no peso."""
    a=np.maximum(np.asarray(mean)/scale,1e-8)
    return np.log(np.maximum(gammaincc(a,np.asarray(capacity)/scale),1e-300))


@dataclass
class GammaModel:
    tipo: str
    advanced: bool
    ids: list
    locations: list
    metadata: dict
    beta: np.ndarray
    seasonal: np.ndarray
    theta: float
    weight_noise: float
    fit_info: dict

    def static_design(self, ids):
        rows=[]
        for ident in ids:
            loc=self.metadata[ident]['ubicacion']
            rows.append([1.]+[float(loc==v) for v in self.locations[1:]]+
                        [float(ident==v) for v in self.ids])
        return np.asarray(rows)

    def daily_mean(self, ids, dates):
        """Matriz fechas × IDs. Los IDs nuevos tienen efecto individual cero."""
        ids=list(ids); dates=pd.DatetimeIndex(dates)
        base=np.exp(np.clip(self.static_design(ids)@self.beta,-12,8))
        if not self.advanced:return np.tile(base,(len(dates),1))
        f=temporal_features(dates)
        # Verano interactúa con colegio; enero se permite solo en ACE.
        general=f[:,:5]@self.seasonal[:5]
        if self.tipo=='ACE':general+=f[:,6]*self.seasonal[6]
        out=np.exp(np.clip(general[:,None],-8,8))*base[None,:]
        schools=np.array([self.metadata[i]['ubicacion']=='colegio' for i in ids])
        out*=np.exp(f[:,5,None]*schools[None,:]*self.seasonal[5])
        return out

    def cumulative_mean(self, ids, starts, ends):
        """Suma exacta de medias diarias en (inicio, fin], sin mes final proxy."""
        ids=list(ids)
        if isinstance(starts,(str,pd.Timestamp)):starts=[starts]*len(ids)
        if isinstance(ends,(str,pd.Timestamp)):ends=[ends]*len(ids)
        result=[]
        for ident,start,end in zip(ids,starts,ends):
            start=pd.Timestamp(start);end=pd.Timestamp(end)
            days=max((end.normalize()-start.normalize()).days,0)
            if days:
                dates=pd.date_range(start.normalize()+pd.Timedelta(days=1),periods=days)
                total=float(self.daily_mean([ident],dates).sum())
            else:total=0.
            # Los timestamps diarios se interpretan a las 06:00, fracción final.
            fraction=(end-start).total_seconds()/86400-days
            if fraction>0:total+=fraction*float(self.daily_mean([ident],[end.normalize()])[0,0])
            elif fraction<0 and days:total+=fraction*float(self.daily_mean([ident],[end.normalize()])[0,0])
            result.append(max(total,0))
        return np.asarray(result)

    def export(self):
        return {'tipo':self.tipo,'advanced':self.advanced,'ids':self.ids,'locations':self.locations,
                'metadata':self.metadata,'beta':self.beta.tolist(),'seasonal':self.seasonal.tolist(),
                'theta':self.theta,'weight_noise':self.weight_noise,'fit_info':self.fit_info,
                'formulation':'X_d~Gamma(mu_d/theta,theta); mass=min(sum(X),C)'}

    @classmethod
    def restore(cls,data):
        data={k:v for k,v in data.items() if k!='formulation'}
        data['beta']=np.asarray(data['beta']);data['seasonal']=np.asarray(data['seasonal'])
        return cls(**data)


def fit_gamma(inventory, history, tipo, advanced=True, ridge=6., maxiter=220):
    """MAP con gradiente vectorizado, convolución báscula y censura derecha.

    Barrio se excluye por confusión con identidad/ubicación. La categoría de peso
    ausente no censurado aporta A<C, evitando imponer cortes ordinales inventados.
    """
    started=time.perf_counter()
    inv=inventory[inventory.tipo==tipo].copy()
    h=history[history.tipo==tipo].copy().sort_values(['fecha','id'])
    h['fecha']=pd.to_datetime(h.fecha)
    meta={r.id:{'ubicacion':r.ubicacion,'barrio':r.barrio,'capacity_kg':float(r.capacidad_kg)} for r in inv.itertuples()}
    ids=sorted(h.id.unique()); locations=sorted(inv.ubicacion.unique())
    model=GammaModel(tipo,advanced,ids,locations,meta,np.zeros(1+len(locations)-1+len(ids)),np.zeros(7),1.,.02,{})
    B=model.static_design(h.id)
    counts=h.id.value_counts()
    C=h.id.map(inv.set_index('id').capacidad_kg).to_numpy(float)
    y=h.kg_recogidos.to_numpy(float)
    cens=(h.estado_observado=='desbordado').to_numpy()
    known=np.isfinite(y)&~cens; missing=~np.isfinite(y)&~cens
    noisy=(y[cens & np.isfinite(y)]/C[cens & np.isfinite(y)]-1)
    sigma=max(.008,1.4826*np.median(np.abs(noisy-np.median(noisy)))) if len(noisy) else .02
    starts=h.fecha-pd.to_timedelta(h.dias_desde_ultima,unit='D')
    dates=pd.date_range(starts.min()+pd.Timedelta(days=1),h.fecha.max())
    dayf=temporal_features(dates)
    school=(h.id.map(inv.set_index('id').ubicacion)=='colegio').to_numpy()
    l=(starts-dates.min()).dt.days.to_numpy()+1
    r=(h.fecha-dates.min()).dt.days.to_numpy()+1
    # l/r indexan acumulados: cumsum[r]-cumsum[l].
    lower=np.maximum(0,y[known]-8*sigma*C[known]);upper=np.minimum(C[known],y[known]+8*sigma*C[known])
    zz,ww=leggauss(32)
    xx=lower[:,None]+(zz[None,:]+1)*(upper-lower)[:,None]/2
    logweights=np.log(ww[None,:]*(upper-lower)[:,None]/2)
    logobs=-.5*((y[known,None]-xx)/(sigma*C[known,None]))**2-np.log(sigma*C[known,None]*np.sqrt(2*np.pi))
    rate=np.clip(y[known]/h.dias_desde_ultima.to_numpy()[known],.1,None)
    initial=np.zeros(len(model.beta)+7+1);initial[0]=np.log(np.median(rate))
    # Start temporal variable with no calendar effect; approximate process scale.
    initial[-1]=np.log(3. if tipo=='TEX' else 1.5)
    nbase=len(model.beta)
    penalty=np.r_[0.,np.full(len(locations)-1,ridge),np.full(len(ids),ridge),np.full(7,ridge/2),0.]
    if not advanced:penalty[nbase:nbase+7]=0

    def means_grad(params):
        base=np.exp(np.clip(B@params[:nbase],-12,9))
        if not advanced:
            exposures=h.dias_desde_ultima.to_numpy(float)
            return base*exposures,None
        temp=params[nbase:nbase+7]
        common=dayf[:,:5]@temp[:5]
        if tipo=='ACE':common+=dayf[:,6]*temp[6]
        ds=np.stack([np.exp(np.clip(common,-8,8)),np.exp(np.clip(common+dayf[:,5]*temp[5],-8,8))])
        sums=[];derivatives=[]
        for is_school in [0,1]:
            w=ds[is_school]; cs=np.r_[0,np.cumsum(w)]
            sums.append(cs[r]-cs[l])
            features=dayf.copy();features[:,5]*=is_school
            if tipo!='ACE':features[:,6]=0
            cw=np.vstack([np.zeros((1,7)),np.cumsum(w[:,None]*features,axis=0)])
            derivatives.append(cw[r]-cw[l])
        e=np.where(school,sums[1],sums[0]); dg=np.where(school[:,None],derivatives[1],derivatives[0])
        return base*e,base[:,None]*dg

    def objective(params):
        M,gradseason=means_grad(params);theta=np.exp(params[-1]);a=np.maximum(M/theta,1e-8)
        ll=np.zeros(len(h)); da=np.zeros(len(h)); dlogtheta=np.zeros(len(h))
        if known.any():
            aa=a[known,None]; t=xx/theta
            lp=(aa-1)*np.log(t)-t-gammaln(aa)-np.log(theta)+logobs+logweights
            norm=logsumexp(lp,axis=1);w=np.exp(lp-norm[:,None])
            derivative=np.log(t)-digamma(aa)
            ll[known]=norm;da[known]=(w*derivative).sum(axis=1)
            dlogtheta[known]=(w*(t-aa-aa*derivative)).sum(axis=1)
        for mask,is_cens in [(cens,True),(missing,False)]:
            if not mask.any():continue
            aa=a[mask];z=C[mask]/theta;eps=np.maximum(aa*1e-4,1e-5)
            fn=gammaincc if is_cens else gammainc
            prob=np.maximum(fn(aa,z),1e-300)
            grad_a=(fn(aa+eps,z)-fn(np.maximum(aa-eps,1e-9),z))/(2*eps)/prob
            ll[mask]=np.log(prob);da[mask]=grad_a
            zpdf=np.exp(aa*np.log(np.maximum(z,1e-12))-z-gammaln(aa))
            dlogtheta[mask]=-aa*grad_a+(1 if is_cens else -1)*zpdf/prob
        nll=-float(ll.sum())+.5*float((penalty*params**2).sum())
        dm=da/theta
        grad=np.zeros_like(params)
        grad[:nbase]=-B.T@(dm*M)
        if advanced:grad[nbase:nbase+7]=-gradseason.T@dm
        grad[-1]=-dlogtheta.sum()
        grad+=penalty*params
        return nll,grad

    bounds=[(-5,5)]+[(-2.5,2.5)]*(nbase-1)+[(-2,2)]*7+[(-4,5)]
    if not advanced:bounds[nbase:nbase+7]=[(0,0)]*7
    if tipo!='ACE':bounds[nbase+6]=(0,0)
    fit=minimize(objective,initial,jac=True,method='L-BFGS-B',bounds=bounds,
                 options={'maxiter':maxiter,'ftol':1e-9,'gtol':1e-4,'maxls':35})
    if not fit.success:
        # Continue from incumbent, never silently mark an iteration-limit as convergence.
        fit=minimize(objective,fit.x,jac=True,method='L-BFGS-B',bounds=bounds,
                     options={'maxiter':maxiter,'ftol':1e-8,'gtol':2e-4,'maxls':50})
    if not np.isfinite(fit.fun):raise RuntimeError('Gamma likelihood no finita')
    model.beta=fit.x[:nbase];model.seasonal=fit.x[nbase:nbase+7];model.theta=float(np.exp(fit.x[-1]));model.weight_noise=float(sigma)
    model.fit_info={'success':bool(fit.success),'status':int(fit.status),'message':str(fit.message),
                    'objective':float(fit.fun),'iterations':int(fit.nit),'n':len(h),'censored':int(cens.sum()),
                    'missing_weight':int((~np.isfinite(y)).sum()),'cutoff':str(h.fecha.max().date()),
                    'ridge':ridge,'quadrature_nodes':32,'elapsed_seconds':time.perf_counter()-started,
                    'max_gradient':float(np.max(np.abs(fit.jac))),
                    'note':'Convolución Gamma+ruido normal; nulo no desbordado aporta F(C); sin sensores.'}
    return model
