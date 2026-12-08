/* Local viewer. All operational figures come from data/app.json, exported by Python. */
"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const green = "#2e6b45", wine = "#9d2533", muted = "#89917e";
  const tripColors = ["#2e6b45", "#a74955", "#6577a3", "#bb954c", "#568f91", "#956ba1", "#6e8360", "#b36d45", "#69757c", "#8e5c72"];
  let data, map, mapLayers, currentRoute, currentKey = "S1_TEX";
  const markerById = new Map();
  let mapBounds;
  const fmt = (v, digits = 0) => v == null || !Number.isFinite(Number(v)) ? "—" : Number(v).toLocaleString("es-ES", {minimumFractionDigits: digits, maximumFractionDigits: digits});
  const money = (v, digits = 2) => v == null ? "—" : `${fmt(v, digits)} €`;
  const pct = (v, digits = 1) => v == null ? "—" : `${fmt(Number(v) * 100, digits)}%`;
  const val = (obj, ...keys) => { for (const k of keys) if (obj && obj[k] != null) return obj[k]; return null; };
  const arr = obj => Array.isArray(obj) ? obj : obj && typeof obj === "object" ? Object.values(obj) : [];
  const esc = text => String(text ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"}[c]));
  const hour = mins => { if (mins == null || !Number.isFinite(Number(mins))) return "—"; const total = Math.round(Number(mins) + 480); return `${String(Math.floor(total / 60)).padStart(2, "0")}:${String(total % 60).padStart(2, "0")}`; };
  const wasteLabel = waste => waste === "TEX" ? "Textil" : waste === "ACE" ? "Aceite" : waste;
  const scenarioLabel = scenario => scenario === "S1" ? "Con sensores" : scenario === "S2" ? "Sin sensores" : scenario;
  const originLabel = origin => ({medido:"Medido", measured:"Medido", estimado:"Estimado", estimated:"Estimado", reconstruido:"Reconstruido", imputed:"Reconstruido", reconstructed:"Reconstruido"}[origin] || origin || "Estimado");
  const originClass = origin => /reconstru|imput/i.test(origin || "") ? "imputed" : /estim/i.test(origin || "") ? "estimated" : "";
  const reasonLabel = reason => ({riesgo_bajo:"Riesgo compatible con aplazamiento", low_risk:"Riesgo compatible con aplazamiento", capacidad_jornada:"Capacidad o tiempo disponible", ventana_centro:"Ventana de acceso al Centro", no_mejora_coste:"Sin beneficio marginal suficiente", capacidad:"Capacidad disponible", jornada:"Fin de jornada"}[reason] || reason || "No seleccionado por la política");
  const inventory = () => arr(data.inventory);
  const invMap = () => new Map(inventory().map(row => [row.id, row]));
  function kpi(label, value, unit = "", note = "", accent = false) { return `<div class="kpi${accent ? " accent" : ""}"><span class="kpi-label">${esc(label)}</span><div class="kpi-value">${esc(value)}${unit ? `<small>${esc(unit)}</small>` : ""}</div><div class="kpi-note">${esc(note)}</div></div>`; }
  function table(target, headers, rows) {
    $(target).innerHTML = rows.length ? `<table><thead><tr>${headers.map(h => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map(row => `<tr>${row.map(cell => `<td>${cell == null ? "—" : cell}</td>`).join("")}</tr>`).join("")}</tbody></table>` : `<div class="empty-message">No hay registros para esta selección.</div>`;
  }
  function emptyChart(id, text = "No hay datos calculados para esta gráfica.") { $(id).innerHTML = `<div class="empty-message">${esc(text)}</div>`; }
  function plot(id, traces, layout = {}) {
    if (!window.Plotly) return emptyChart(id, "No se pudo cargar la biblioteca local de gráficos.");
    if (!traces.length || traces.every(t => !t.x?.length && !t.y?.length && !t.z?.length)) return emptyChart(id);
    const base = {paper_bgcolor:"#fff", plot_bgcolor:"#fff", font:{family:"Segoe UI, Arial, sans-serif",size:10,color:"#7b8777"}, margin:{l:55,r:20,t:12,b:45}, colorway:[green,wine,"#b69858","#728ca1"], hoverlabel:{font:{family:"Segoe UI, Arial, sans-serif",size:11}}, xaxis:{gridcolor:"#f0f3ed",zeroline:false,linecolor:"#e2e8dd",automargin:true}, yaxis:{gridcolor:"#edf1e8",zeroline:false,automargin:true}, legend:{orientation:"h",y:-.22,x:0,font:{size:10}}, ...layout};
    return Plotly.react(id, traces, base, {responsive:true,displaylogo:false,displayModeBar:false,scrollZoom:false});
  }
  function plotBars(id, labels, series, options={}) { return plot(id, series.map(s=>({type:"bar",name:s.name,x:labels,y:s.values,marker:{color:s.color},hovertemplate:"%{x}<br>%{y:,.2f}<extra>%{fullData.name}</extra>"})), {barmode:options.stacked?"stack":"group",yaxis:{title:options.unit||"",gridcolor:"#edf1e8"},...options.layout}); }
  function setView(view) {
    if (!$(`view-${view}`)) view="operaciones";
    document.querySelectorAll(".view").forEach(el => el.classList.toggle("active", el.id === `view-${view}`));
    document.querySelectorAll(".nav-item").forEach(el => { const active=el.dataset.view===view; el.classList.toggle("active",active); if(active)el.setAttribute("aria-current","page");else el.removeAttribute("aria-current"); });
    const labels={operaciones:"Operaciones y rutas",historico:"Diagnóstico histórico",modelo:"Modelo predictivo",direccion:"Dirección y decisión"};
    $("breadcrumb").textContent=labels[view]; document.title=`Madre Coraje · ${labels[view]}`;
    if(location.hash!==`#${view}`) history.replaceState(null,"",`#${view}`);
    if(view==="operaciones" && map) setTimeout(()=>map.invalidateSize(),30);
    setTimeout(()=>document.querySelectorAll(`#view-${view} .js-plotly-plot`).forEach(el=>Plotly.Plots.resize(el)),35);
    window.scrollTo({top:0,behavior:"auto"});
  }
  function initMap() {
    if(!window.L) { $("map").innerHTML='<div class="empty-message">No se pudo cargar Leaflet local.</div>'; return; }
    map=L.map("map",{zoomControl:false,attributionControl:true,minZoom:11,maxZoom:18,zoomSnap:.25,zoomAnimation:false,fadeAnimation:false}).setView([36.688,-6.12],13);
    L.control.zoom({zoomInTitle:"Acercar",zoomOutTitle:"Alejar"}).addTo(map);
    map.attributionControl.addAttribution("Leaflet · Vista geográfica esquemática local");
    mapLayers=L.layerGroup().addTo(map); L.control.scale({imperial:false,maxWidth:90,position:"bottomleft"}).addTo(map);
    const key=L.control({position:"bottomright"});key.onAdd=()=>{const el=L.DomUtil.create("div","map-key");el.innerHTML='<strong>RED Y SERVICIO</strong><div><i style="background:#2e6b45"></i>Atendido · número de parada</div><div><i class="faint" style="background:#819475"></i>Aplazado</div><div><span class="dash"></span>Viaje de recogida</div><div class="origin-key">Detalle: medido / estimado / reconstruido</div>';L.DomEvent.disableClickPropagation(el);return el;};key.addTo(map);
  }
  function fillColor(level) { if(level==null)return "#b4b5a8"; const x=Math.max(0,Math.min(100,Number(level))); if(x<40)return "#7eab87"; if(x<65)return "#b7b76d";if(x<85)return "#d2a35a";return "#a9474c"; }
  function routeStops(route) { return arr(route.trips).flatMap((t,i)=>arr(t.stops).map((s,j)=>({...s,trip:val(t,"index","trip")??i+1,order:val(s,"order","sequence")??j+1}))); }
  function routeContainers(route) { const list=arr(route.containers); return list.length?list:arr(route.states); }
  function summary(route) { return route.summary||{}; }
  function renderOperations() {
    currentKey=`${$("scenario-select").value}_${$("waste-select").value}`;
    currentRoute=data.routes?.[currentKey];
    if(!currentRoute)throw new Error(`No existe la solución ${currentKey} en el archivo de resultados.`);
    const s=summary(currentRoute),trips=arr(currentRoute.trips),stops=routeStops(currentRoute),rows=routeContainers(currentRoute),served=new Set(stops.map(r=>r.id));
    const n=val(s,"containers","served","n_served")??served.size;
    const def=rows.filter(r=>!served.has(r.id));
    $("operation-kpis").innerHTML=[kpi("Contenedores",fmt(n),"",`${def.length} aplazados`,true),kpi("Carga esperada",fmt(val(s,"kg_expected","expected_kg")),"kg","Masa física estimada"),kpi("Distancia",fmt(val(s,"km","distance_km"),1),"km","Matriz original"),kpi("Viajes",fmt(val(s,"trips","n_trips")??trips.length),"","Con descarga en BASE"),kpi("Fin de jornada",hour(val(s,"finish_min","end_min")),"","Regresado y descargado"),kpi("Coste previsto",fmt(val(s,"total_cost","cost"),2),"€","Transporte + personal + episodios"),kpi("Episodios esperados",fmt(val(s,"expected_overflows","expected_episodes"),2),"","Hasta próxima oportunidad")].join("");
    $("map-subtitle").textContent=`${scenarioLabel($("scenario-select").value)} · ${wasteLabel($("waste-select").value)} · ${fmt(n)} paradas planificadas`;
    $("route-sheet-subtitle").textContent=`23/11/2026 · ${scenarioLabel($("scenario-select").value)} · ${wasteLabel($("waste-select").value)} · Salida BASE 08:00`;
    $("day-timeline").innerHTML=trips.map((t,i)=>`<div class="timeline-item"><span class="trip-dot" style="background:${tripColors[i%tripColors.length]}">${esc(val(t,"index","trip")??i+1)}</span><div class="timeline-content"><div class="timeline-title"><span>Viaje ${esc(val(t,"index","trip")??i+1)}</span><span>${hour(t.start_min)}–${hour(t.end_min)}</span></div><div class="timeline-text">${arr(t.stops).length} paradas · Descarga ${hour(t.return_min)}–${hour(t.end_min)}</div><div class="timeline-stats"><span>${fmt(t.km,1)} km</span><span>${fmt(t.kg_expected)} kg</span></div></div></div>`).join("")||'<div class="empty-message">Sin salida programada.</div>';
    const valid=currentRoute.validation?.valid;
    $("route-status").className=`route-status${valid===false?" warn":""}`;
    $("route-status").textContent=valid===true?"✓ Ruta comprobada por el validador independiente":valid===false?"Revisión de factibilidad pendiente: consulte el informe de validación.":"Reserva robusta de carga · Horarios y descargas incluidos";
    table("trip-table",["Viaje","Salida","Retorno","Descargado","Paradas","Km","Kg esperados / reserva"],trips.map((t,i)=>[`<span class="badge" style="color:${tripColors[i%tripColors.length]}">${esc(val(t,"index","trip")??i+1)}</span>`,hour(t.start_min),hour(t.return_min),hour(t.end_min),fmt(arr(t.stops).length),fmt(t.km,2),`${fmt(t.kg_expected)} / ${fmt(t.kg_reserved)} kg`]));
    const cmps=[{name:"Transporte",amount:s.transport_cost,color:green},{name:"Conductor · tiempo activo",amount:s.driver_cost,color:"#b7aa80"},{name:"Episodios nuevos esperados",amount:s.overflow_cost,color:wine}];
    const ct=Number(s.total_cost)||1;
    $("cost-breakdown").innerHTML=cmps.map(c=>`<div class="cost-line"><span>${esc(c.name)}</span><strong>${money(c.amount)}</strong></div>`).join("")+`<div class="cost-line total"><span>Coste total previsto</span><strong>${money(s.total_cost)}</strong></div><div class="cost-bar">${cmps.map(c=>`<span style="width:${100*Number(c.amount||0)/ct}%;background:${c.color}"></span>`).join("")}</div>`;
    $("risk-note").textContent=`${money(s.cost_per_kg)} por kg esperado. Los episodios ya ocurridos antes de decidir no vuelven a cobrarse; el riesgo residual tras vaciar puede ser positivo.`;
    const inv=invMap();
    table("stop-table",["Viaje / orden","Contenedor","Barrio","Llegada","Fin servicio","Kg esperados","Origen","Acceso"],stops.map(r=>{const c=rows.find(x=>x.id===r.id)||{},v=inv.get(r.id)||{};const orig=val(c,"origin","source");return [`${esc(r.trip)} / ${esc(r.order)}`,`<button class="table-id" data-focus-id="${esc(r.id)}">${esc(r.id)}</button>`,esc(v.barrio||c.barrio),hour(val(r,"arrival_min","service_start_min")),hour(r.service_end_min),fmt(r.kg_expected,1),`<span class="origin ${originClass(orig)}">${esc(originLabel(orig))}</span>`,v.zona_restringida==="si"?'<span class="badge wine">08:00–11:00</span>':"General"];}));
    $("deferred-count").textContent=`${def.length} APLAZADOS`;
    table("deferred-table",["Contenedor","Barrio","Nivel","Riesgo de aplazar","Origen","Motivo"],def.map(c=>[`<button class="table-id" data-focus-id="${esc(c.id)}">${esc(c.id)}</button>`,esc(inv.get(c.id)?.barrio||c.barrio),`${fmt(c.level_pct,1)}%`,pct(c.p_defer),`<span class="origin ${originClass(c.origin)}">${esc(originLabel(c.origin))}</span>`,esc(reasonLabel(val(c,"defer_reason","reason","motivo")))]));
    renderMap(rows,stops,trips);
  }
  function renderMap(rows,stops,trips) {
    if(!map)return;
    mapLayers.clearLayers();markerById.clear();const inv=invMap();
    const base=inv.get("BASE");if(!base)return;
    const baseLL=[Number(base.lat),Number(base.lon)];
    const districts=new Map();
    rows.forEach(c=>{const v=inv.get(c.id)||c;if(v.lat==null||v.lon==null)return;const group=districts.get(v.barrio)||[];group.push(v);districts.set(v.barrio,group);});
    districts.forEach((g,b)=>{if(!b)return;const lat=g.reduce((a,x)=>a+Number(x.lat),0)/g.length,lon=g.reduce((a,x)=>a+Number(x.lon),0)/g.length;L.marker([lat,lon],{icon:L.divIcon({className:"district-label",html:esc(b),iconSize:[100,12],iconAnchor:[50,-15]}),interactive:false,zIndexOffset:-500}).addTo(mapLayers);});
    const stopIndex=new Map(stops.map(s=>[s.id,s]));
    trips.forEach((t,i)=>{const ll=[baseLL,...arr(t.stops).map(s=>inv.get(s.id)).filter(Boolean).map(v=>[+v.lat,+v.lon]),baseLL];L.polyline(ll,{color:tripColors[i%tripColors.length],weight:2.5,opacity:.8,dashArray:i%2?"5 4":undefined}).addTo(mapLayers).bindTooltip(`Viaje ${esc(val(t,"index","trip")??i+1)} · ${fmt(t.km,2)} km de matriz`);});
    rows.forEach(c=>{
      const v=inv.get(c.id)||c;if(v.lat==null||v.lon==null)return;
      const stop=stopIndex.get(c.id),served=!!stop,orig=val(c,"origin","source"),cap=val(c,"capacity_kg","capacidad_kg")??v.capacidad_kg;
      const m=L.circleMarker([+v.lat,+v.lon],{radius:served?9:5.5,color:served?"#fff":"#76886c",weight:served?1.8:1,fillColor:fillColor(c.level_pct),fillOpacity:served?1:.44,opacity:served?1:.65}).addTo(mapLayers);
      const risk=c.p_defer,pre=val(c,"p_pre","risk_before_arrival")??stop?.p_pre,post=val(c,"p_post","risk_after_collection")??stop?.p_post;
      m.bindPopup(`<h3>${esc(c.id)} · ${esc(wasteLabel(c.tipo||v.tipo))}</h3><div style="color:#8b9784;margin-bottom:8px">${esc(v.barrio||c.barrio)} · ${esc(v.ubicacion||"")}</div><div class="popup-row"><span>Nivel físico</span><strong>${fmt(c.level_pct,1)}%</strong></div><div class="popup-row"><span>Origen</span><span class="origin ${originClass(orig)}">${esc(originLabel(orig))}</span></div><div class="popup-row"><span>Carga esperada</span><strong>${fmt(c.kg_expected,1)} / ${fmt(cap)} kg</strong></div><div class="popup-row"><span>Intervalo físico</span><span>${fmt(c.kg_p05,1)}–${fmt(c.kg_p95,1)} kg</span></div><div class="popup-row"><span>Ritmo estimado</span><span>${fmt(c.rate_kg_day,2)} kg/día</span></div><div class="popup-row"><span>Riesgo al aplazar</span><strong>${pct(risk)}</strong></div>${pre!=null?`<div class="popup-row"><span>Antes de llegar</span><span>${pct(pre)}</span></div>`:""}${post!=null?`<div class="popup-row"><span>Tras vaciar</span><span>${pct(post)}</span></div>`:""}${served?`<div class="popup-reason">Viaje ${esc(stop.trip)} · Parada ${esc(stop.order)} · ${hour(stop.arrival_min)}</div>`:`<div class="popup-reason">Aplazado · ${esc(reasonLabel(val(c,"defer_reason","reason","motivo")))}</div>`}`);
      m.bindTooltip(served?String(stop.order):`${c.id} · ${fmt(c.level_pct)}%`,served?{permanent:true,direction:"center",className:"stop-number"}:{direction:"top"});
      markerById.set(c.id,m);
    });
    L.marker(baseLL,{icon:L.divIcon({className:"",html:'<span class="base-marker">⌂</span>',iconSize:[30,30],iconAnchor:[15,15]})}).addTo(mapLayers).bindPopup('<h3>BASE · Guadalcacín</h3>Sede logística · C/ Cañada Ancha s/n.<br>Todos los viajes salen y regresan a este punto.').bindTooltip("BASE · GUADALCACÍN",{permanent:true,direction:"top",offset:[0,-15],className:"base-label"});
    mapBounds=L.latLngBounds([baseLL,...rows.map(c=>inv.get(c.id)||c).filter(c=>c.lat!=null&&c.lon!=null).map(c=>[+c.lat,+c.lon])]);map.fitBounds(mapBounds,{padding:[35,30]});
  }
  function hval(row,...keys){return val(row,...keys);}
  function renderHistory(){
    const h=data.historical||{},by=h.by_waste||h.summary||{},entries=["TEX","ACE"].map(w=>({w,...(by[w]||{})}));
    const nsum=keys=>entries.reduce((s,r)=>s+Number(hval(r,...keys)||0),0);
    const n=nsum(["visits","visitas"]),kg=nsum(["kg_registered","kg_raw","kg_observados","registered_kg"]),empty=nsum(["almost_empty","casi_vacios","empty_visits"]),overflow=nsum(["overflows","desbordados","overflow_visits"]);
    $("history-kpis").innerHTML=[kpi("Visitas registradas",fmt(n),"","Textil y aceite",true),kpi("Kg registrados",fmt(kg),"kg","Sin imputar pesos ausentes"),kpi("Casi vacíos",fmt(empty),"",n?`${fmt(100*empty/n,2)}% de las visitas`:""),kpi("Desbordamientos",fmt(overflow),"",n?`${fmt(100*overflow/n,2)}% de las visitas`:""),kpi("Km reconstruidos",fmt(nsum(["km","km_reconstructed","distance_km"]),1),"km","Orden no observado"),kpi("Trabajo estimado",fmt(nsum(["hours","hours_reconstructed","work_hours","active_hours_estimated"]),1),"h","Incluye servicio y descargas"),kpi("Coste total",fmt(nsum(["total_cost","cost_total"]),0),"€","2025 · costes reconstruidos")].join("");
    const metricRows=[
      ["Visitas",r=>fmt(hval(r,"visits","visitas"))],
      ["Kg registrados conocidos",r=>`${fmt(hval(r,"kg_registered","kg_raw","kg_observados","registered_kg"),1)} kg`],
      ["Pesos ausentes",r=>fmt(hval(r,"missing_weights","pesos_ausentes","missing_kg"))],
      ["Cobertura de peso",r=>{const v=hval(r,"weight_coverage","coverage");const nv=Number(hval(r,"visits","visitas"));const missing=Number(hval(r,"missing_weights","pesos_ausentes","missing_kg"));return pct(v??(nv?(nv-missing)/nv:null));}],
      ["Kg físicos estimados",r=>`${fmt(hval(r,"kg_physical_estimated","kg_estimated","estimated_physical_kg"),1)} kg`],
      ["Casi vacíos",r=>{const c=hval(r,"almost_empty","casi_vacios","empty_visits"),v=hval(r,"visits","visitas");return`${fmt(c)} · ${pct(v?c/v:null)}`;}],
      ["Desbordamientos",r=>{const c=hval(r,"overflows","desbordados","overflow_visits"),v=hval(r,"visits","visitas");return`${fmt(c)} · ${pct(v?c/v:null)}`;}],
      ["Km reconstruidos",r=>fmt(hval(r,"km","km_reconstructed","distance_km"),2)],
      ["Horas estimadas",r=>fmt(hval(r,"hours","hours_reconstructed","work_hours","active_hours_estimated"),2)],
      ["Transporte",r=>money(hval(r,"transport_cost","cost_transport"))],
      ["Conductor",r=>money(hval(r,"driver_cost","cost_driver"))],
      ["Desbordamientos",r=>money(hval(r,"overflow_cost","cost_overflow"))],
      ["Coste total",r=>`<strong>${money(hval(r,"total_cost","cost_total"))}</strong>`],
      ["€/kg registrado",r=>money(hval(r,"cost_per_registered_kg","cost_per_kg_registered","cost_per_kg_raw"),4)],
      ["€/kg físico estimado",r=>money(hval(r,"cost_per_physical_kg","cost_per_kg_estimated","cost_per_kg_physical_estimated","cost_per_kg"),4)]
    ];
    table("history-table",["Indicador","Textil","Aceite"],metricRows.map(([name,fn])=>[esc(name),fn(entries[0]),fn(entries[1])]));
    const monthly=arr(h.monthly),months=[...new Set(monthly.map(r=>String(val(r,"month","mes","fecha")||"").slice(0,7)))].sort();
    plot("history-monthly-chart",["TEX","ACE"].map(w=>({type:"scatter",mode:"lines+markers",name:wasteLabel(w),x:months,y:months.map(m=>{const row=monthly.find(r=>(r.tipo||r.waste)===w&&String(val(r,"month","mes","fecha")).slice(0,7)===m);return row?val(row,"kg_registered","kg_raw","kg_observados","kg"):null;}),line:{width:2},marker:{size:5}})),{yaxis:{title:"kg registrados",gridcolor:"#edf1e8"}});
    plotBars("history-state-chart",["Textil","Aceite"],[{name:"Casi vacío",values:entries.map(r=>100*Number(hval(r,"almost_empty","casi_vacios","empty_visits"))/Number(hval(r,"visits","visitas"))),color:"#bdab72"},{name:"Desbordado",values:entries.map(r=>100*Number(hval(r,"overflows","desbordados","overflow_visits"))/Number(hval(r,"visits","visitas"))),color:wine}],{unit:"% de visitas"});
    const hetero=arr(h.heterogeneity||h.by_container).sort((a,b)=>String(a.id).localeCompare(String(b.id)));
    plot("history-container-chart",["TEX","ACE"].map(w=>{const rows=hetero.filter(r=>(r.tipo||r.waste)===w);return{type:"bar",name:wasteLabel(w),x:rows.map(r=>r.id),y:rows.map(r=>{const p=val(r,"overflow_rate","overflow_fraction");if(p!=null)return 100*p;const q=val(r,"desbordados_pct","overflow_pct");if(q!=null)return q;return 100*Number(val(r,"overflows","desbordados"))/Number(val(r,"visits","visitas"));}),hovertemplate:"%{x}<br>%{y:.1f}% desbordado<extra>%{fullData.name}</extra>"};}),{xaxis:{tickangle:-60,tickfont:{size:8},gridcolor:"#f0f3ed"},yaxis:{title:"% de visitas",gridcolor:"#edf1e8"},margin:{l:55,r:20,t:12,b:75}});
  }
  function modelMetrics(){
    const p=data.predictive||{};if(Array.isArray(p.metrics))return p.metrics;
    const root=p.metrics||p.validation?.metrics||p.validation||{},found=[];
    function walk(obj,path=[]){if(!obj||typeof obj!=="object")return;if(val(obj,"mae","MAE","mae_kg")!=null){found.push({...obj,model:obj.model||path.find(x=>/baseline|gamma|principal/i.test(x))||path[0],waste:obj.waste||obj.tipo||path.find(x=>/^(TEX|ACE)$/.test(x))});return;}Object.entries(obj).forEach(([k,v])=>walk(v,[...path,k]));}walk(root);return found;
  }
  function modelPredictions(){return arr(data.predictive?.predictions||data.predictive?.validation_predictions||data.predictive?.validation?.predictions);}
  function selectedModel(){return data.predictive?.selected_model||"gamma";}
  function renderModel(){
    const p=data.predictive||{},metrics=modelMetrics(),selected=selectedModel();
    $("model-status").innerHTML=`<strong>Modelo operativo: ${esc(selected)}</strong><p>${esc(p.selection_reason||p.method_note||"Selección realizada en particiones temporales internas; parámetros congelados antes de evaluar el holdout y contrastar los sensores.")}</p>`;
    table("model-table",["Modelo","Residuo","n peso","MAE kg","RMSE kg","Sesgo kg","TP / FP / FN / TN","Recall","Precisión","F1","Cobertura","Brier"],metrics.map(r=>{const cls=r.alerts||r.classification||r;return[esc(r.model),esc(wasteLabel(r.waste||r.tipo)),fmt(val(r,"n","n_weight","n_uncensored","n_exact")),fmt(val(r,"mae","MAE","mae_kg"),2),fmt(val(r,"rmse","RMSE","rmse_kg"),2),fmt(val(r,"bias","sesgo","bias_kg"),2),[val(cls,"tp","TP"),val(cls,"fp","FP"),val(cls,"fn","FN"),val(cls,"tn","TN")].map(x=>fmt(x)).join(" / "),pct(val(cls,"recall")),pct(val(cls,"precision")),fmt(val(cls,"f1","f1_score"),3),pct(val(r,"coverage","interval_coverage","coverage_90")),fmt(val(cls,"brier","brier_score")??val(r,"brier"),3)];}));
    let rows=modelPredictions();const selectedRows=rows.filter(r=>!r.model||r.model===selected);if(selectedRows.length)rows=selectedRows;
    const known=rows.filter(r=>val(r,"observed_kg","observed","kg_recogidos","actual_kg")!=null&&!val(r,"censored","is_censored","desbordado"));
    const points=known.map(r=>({x:Number(val(r,"observed_kg","observed","kg_recogidos","actual_kg")),y:Number(val(r,"predicted_kg","predicted","kg_predicted","kg_expected","prediction")),id:r.id,tipo:r.tipo||r.waste})).filter(r=>Number.isFinite(r.x)&&Number.isFinite(r.y));
    const max=Math.max(1,...points.flatMap(r=>[r.x,r.y]));
    plot("prediction-chart",[...['TEX','ACE'].map(w=>{const group=points.filter(r=>r.tipo===w);return{type:"scatter",mode:"markers",name:wasteLabel(w),x:group.map(r=>r.x),y:group.map(r=>r.y),text:group.map(r=>r.id),marker:{size:5,opacity:.6},hovertemplate:"%{text}<br>Observado %{x:.1f} kg<br>Previsto %{y:.1f} kg<extra></extra>"};}),...(points.length?[{type:"scatter",mode:"lines",name:"Referencia y=x",x:[0,max],y:[0,max],line:{color:"#bdc9b5",dash:"dot",width:1}}]:[])],{xaxis:{title:"Peso observado (kg)",gridcolor:"#edf1e8"},yaxis:{title:"Masa prevista (kg)",gridcolor:"#edf1e8"}});
    renderConfusion();
    const intervals=known.filter(r=>val(r,"p05","kg_p05","lower")!=null&&val(r,"p95","kg_p95","upper")!=null).slice(0,35);
    const predicted=intervals.map(r=>Number(val(r,"predicted_kg","predicted","kg_expected","prediction")));
    plot("interval-chart",intervals.length?[{type:"scatter",mode:"markers",name:"Predicción e intervalo",x:intervals.map((_,i)=>i+1),y:predicted,error_y:{type:"data",symmetric:false,array:intervals.map((r,i)=>Math.max(0,Number(val(r,"p95","kg_p95","upper"))-predicted[i])),arrayminus:intervals.map((r,i)=>Math.max(0,predicted[i]-Number(val(r,"p05","kg_p05","lower")))),color:"#b1c6a9",thickness:1,width:2},marker:{color:green,size:4}},{type:"scatter",mode:"markers",name:"Observado",x:intervals.map((_,i)=>i+1),y:intervals.map(r=>val(r,"observed_kg","observed","kg_recogidos","actual_kg")),marker:{color:wine,size:4,symbol:"x"}}]:[],{xaxis:{title:"Primeras visitas pesadas no censuradas",gridcolor:"#edf1e8"},yaxis:{title:"kg",gridcolor:"#edf1e8"}});
    const calib=arr(p.calibration||p.validation?.calibration);
    if(calib.length)plot("calibration-chart",[{type:"scatter",mode:"lines+markers",name:"Modelo",x:calib.map(r=>val(r,"predicted","mean_probability","p_mean")),y:calib.map(r=>val(r,"observed","observed_rate","frequency")),text:calib.map(r=>`n=${val(r,"n","count")}`),line:{color:green},hovertemplate:"Predicho %{x:.2f}<br>Observado %{y:.2f}<br>%{text}<extra></extra>"},{type:"scatter",mode:"lines",name:"Referencia",x:[0,1],y:[0,1],line:{color:"#c7cdbc",dash:"dot"}}],{xaxis:{title:"Riesgo medio predicho",range:[0,1],gridcolor:"#edf1e8"},yaxis:{title:"Frecuencia observada",range:[0,1],gridcolor:"#edf1e8"}});
    else {
      const ev=rows.filter(r=>val(r,"overflow_probability","p_overflow","p_defer")!=null&&val(r,"overflow_actual","is_overflow","censored","desbordado")!=null),bins=[];
      for(let b=0;b<5;b++){const group=ev.filter(r=>{const v=Number(val(r,"overflow_probability","p_overflow","p_defer"));return v>=b/5&&(v<(b+1)/5||(b===4&&v===1));});if(group.length)bins.push({n:group.length,x:group.reduce((a,r)=>a+Number(val(r,"overflow_probability","p_overflow","p_defer")),0)/group.length,y:group.reduce((a,r)=>a+Number(!!val(r,"overflow_actual","is_overflow","censored","desbordado")),0)/group.length});}
      plot("calibration-chart",bins.length?[{type:"scatter",mode:"lines+markers",name:"Modelo",x:bins.map(r=>r.x),y:bins.map(r=>r.y),text:bins.map(r=>`n=${r.n}`),hovertemplate:"Predicho %{x:.2f}<br>Observado %{y:.2f}<br>%{text}<extra></extra>"},{type:"scatter",mode:"lines",name:"Referencia",x:[0,1],y:[0,1],line:{color:"#c7cdbc",dash:"dot"}}]:[],{xaxis:{title:"Riesgo medio predicho",range:[0,1],gridcolor:"#edf1e8"},yaxis:{title:"Frecuencia observada",range:[0,1],gridcolor:"#edf1e8"}});
    }
    const sc=p.sensor_comparison||p.sensor_contrast||data.comparison?.sensor_comparison||data.comparison?.sensors||{},sr=arr(sc.rows||sc.predictions||sc.pairs);
    $("sensor-n").textContent=`${fmt(val(sc,"n","n_valid")??sr.length)} PARES OBSERVADOS`;
    $("sensor-kpis").innerHTML=`<div><strong>${fmt(val(sc,"mae_pct","mae_percentage_points","mae_pp"),2)}</strong>MAE en puntos porcentuales</div><div><strong>${fmt(val(sc,"mae_kg","mae_equivalent_kg"),2)} kg</strong>Error equivalente de masa</div><div><strong>${fmt(val(sc,"missing","n_missing")??(sc.n!=null?90-sc.n:null))}</strong>Sin contraste directo</div>`;
    plot("sensor-chart",sr.length?[{type:"scatter",mode:"markers",name:"Contenedores",x:sr.map(r=>val(r,"observed_pct","sensor_pct","measured_pct","nivel_pct")),y:sr.map(r=>val(r,"predicted_pct","estimated_pct","level_pct")),text:sr.map(r=>r.id),marker:{size:6,color:green,opacity:.7},hovertemplate:"%{text}<br>Sensor %{x:.1f}%<br>Estimado %{y:.1f}%<extra></extra>"},{type:"scatter",mode:"lines",name:"Referencia",x:[0,100],y:[0,100],line:{color:"#c4cdbd",dash:"dot",width:1}}]:[],{xaxis:{title:"Sensor observado (%)",range:[0,105],gridcolor:"#edf1e8"},yaxis:{title:"S2 estimado (%)",range:[0,105],gridcolor:"#edf1e8"}});
  }
  function renderConfusion(){
    const m=modelMetrics(),w=$("confusion-waste").value,selected=selectedModel();let r=m.find(x=>(x.waste||x.tipo)===w&&x.model===selected)||m.find(x=>(x.waste||x.tipo)===w&&/gamma/i.test(x.model||""))||m.find(x=>(x.waste||x.tipo)===w);if(!r)return emptyChart("confusion-chart");r=r.alerts||r.classification||r;
    const tp=val(r,"tp","TP"),fp=val(r,"fp","FP"),fn=val(r,"fn","FN"),tn=val(r,"tn","TN");if([tp,fp,fn,tn].some(x=>x==null))return emptyChart("confusion-chart");
    plot("confusion-chart",[{type:"heatmap",z:[[tn,fp],[fn,tp]],x:["No alerta","Alerta"],y:["Sin desborde","Desborde"],text:[[String(tn),String(fp)],[String(fn),String(tp)]],texttemplate:"%{text}",textfont:{size:24},colorscale:[[0,"#f1f5ec"],[1,"#376d3f"]],showscale:false,hovertemplate:"%{y} · %{x}<br>%{z} visitas<extra></extra>"}],{margin:{l:105,r:25,t:20,b:55},xaxis:{title:"Predicción",side:"bottom"},yaxis:{title:"Observación",autorange:"reversed"}});
  }
  function annualPolicies(){const a=data.annual||{};if(Array.isArray(a.policies))return a.policies;const b=a.by_policy||a.summary||a.policies||{};return Object.entries(b).map(([policy,r])=>({policy,...r}));}
  function policyName(r){const s=val(r,"sensors","n_sensors");if(s!=null)return Number(s)===0?"Sin sensores":Number(s)===90?"90 sensores":`${s} sensores`;return scenarioLabel(r.policy||r.scenario||r.name||"");}
  function renderEconomics(){
    const a=data.annual||{},sen=data.sensitivity||{},e=a.economics||data.economics||{},pol=annualPolicies();
    const no=pol.find(r=>Number(val(r,"sensors","n_sensors"))===0||r.policy==="S2"),yes=pol.find(r=>Number(val(r,"sensors","n_sensors"))===90||r.policy==="S1");
    const op=val(a,"operating_saving","annual_operating_saving")??val(e,"operating_saving","annual_operating_saving"),net=val(a,"net_saving","annual_net_saving")??val(e,"net_saving","annual_net_saving"),sensorcost=val(a,"sensor_annual_equivalent","sensors_annual_cost")??val(e,"sensor_annual_equivalent","sensors_annual_cost")??val(yes,"sensor_cost","sensors_cost");
    const be=val(sen,"break_even_installation","break_even_price","p_star")??val(e,"break_even_installation","p_star");
    const investment=val(e,"investment","initial_investment")??val(a,"investment","initial_investment"),payback=val(e,"payback_years","payback")??val(a,"payback_years");
    const paybackNote=a.pays_back_within_life===false?"Supera vida útil de 5 años":payback==null?"Sin recuperación con ese flujo":"Recuperación simple";
    $("economic-kpis").innerHTML=[kpi("Ahorro operativo",fmt(op,0),"€/año","90 sensores frente a ninguno",true),kpi("Coste anual sensores",fmt(sensorcost,0),"€/año","Amortización + mantenimiento"),kpi("Ahorro neto",fmt(net,0),"€/año","Después del coste de sensores"),kpi("Precio de equilibrio",fmt(be,2),"€/sensor","Umbral teórico · políticas fijas"),kpi("Inversión inicial",fmt(investment,0),"€","90 sensores instalados"),kpi("Recuperación simple",fmt(payback,1),"años",paybackNote),kpi("Réplicas emparejadas",fmt(val(a,"replicas","n_replicates","replications")),"","Año tipo, no observado")].join("");
    const rec=val(a,"recommendation")??val(e,"recommendation")??data.comparison?.recommendation;
    const recText=typeof rec==="object"?(rec.text||rec.description||JSON.stringify(rec)):rec;
    $("recommendation").innerHTML=`<div class="recommendation-icon" aria-hidden="true">↗</div><div><h2>${esc(recText||"Consulte los resultados y su incertidumbre")}</h2><p>${esc(a.recommendation_note||e.recommendation_note||"La decisión se refiere al año tipo simulado y a las hipótesis de demanda, capacidad y coste. No es una afirmación sobre un año realmente observado.")}</p></div>`;
    const routes=Object.entries(data.routes||{});
    table("daily-table",["Escenario","Residuo","Paradas","Viajes","Kg","Km","Fin descargado","Episodios previstos","Coste total"],routes.map(([key,r])=>{const s=summary(r);return[esc(scenarioLabel(key.slice(0,2))),esc(wasteLabel(key.slice(3))),fmt(val(s,"containers","served")),fmt(val(s,"trips","n_trips")),fmt(s.kg_expected,1),fmt(s.km,2),hour(val(s,"finish_min","end_min")),fmt(val(s,"expected_overflows","expected_episodes"),2),money(s.total_cost)];}));
    const cmp=data.comparison||{};
    table("daily-common-table",["Escenario","Residuo","Kg comunes esperados","Episodios comunes","Coste común"],arr(cmp.routes).map(r=>[esc(scenarioLabel(r.scenario)),esc(wasteLabel(r.waste)),fmt(r.kg_expected_common,1),fmt(r.expected_overflows_common,2),money(r.total_cost_common)]));
    $("daily-common").textContent=cmp.reference||cmp.note||cmp.common_reference_note||"Reevaluación aproximada común, distinta de las expectativas propias; incertidumbre de medida y ritmo.";
    const annualTotal=r=>val(r,"total_cost","annual_total_cost","cost_total");
    const cats=pol.map(policyName);
    plotBars("annual-cost-chart",cats,[{name:"Transporte",values:pol.map(r=>r.transport_cost),color:green},{name:"Conductor",values:pol.map(r=>r.driver_cost),color:"#b8ac84"},{name:"Episodios",values:pol.map(r=>r.overflow_cost),color:wine},{name:"Sensores (CAE)",values:pol.map(r=>val(r,"sensor_cost","sensors_cost","sensor_annual_cost")),color:"#718398"}],{stacked:true,unit:"€/año"});
    table("annual-table",["Política","Km","Horas","Kg recuperados","Kg perdidos","Episodios","Coste operativo","CAE total","€/kg"],pol.map(r=>[esc(policyName(r)),fmt(r.km,1),fmt(r.hours,1),fmt(val(r,"kg_collected","kg_recovered","collected_kg")),fmt(val(r,"kg_lost","lost_kg")),fmt(val(r,"episodes","overflows","overflow_episodes"),1),money(val(r,"operating_cost","operational_cost")),money(annualTotal(r)),money(val(r,"cost_per_kg"),3)]));
    const grid=arr(sen.price_grid||sen.installation_grid||sen.curve||sen.points);
    const prices=grid.map(r=>Number(val(r,"price","installation_price","p")));
    plot("sensitivity-chart",grid.length?[{type:"scatter",mode:"lines",name:"Ahorro neto anual",x:prices,y:grid.map(r=>val(r,"net_saving","saving","net")),line:{color:green,width:2.5},fill:"tozeroy",fillcolor:"rgba(46,107,69,.055)"},{type:"scatter",mode:"lines",name:"Indiferencia",x:[Math.min(...prices),Math.max(...prices)],y:[0,0],line:{color:"#bac5b0",dash:"dot",width:1}}]:[],{xaxis:{title:"Precio instalado por sensor (€)",gridcolor:"#edf1e8"},yaxis:{title:"Ahorro neto anual (€)",gridcolor:"#edf1e8"},...(be!=null?{shapes:[{type:"line",xref:"x",yref:"paper",x0:be,x1:be,y0:0,y1:1,line:{color:wine,width:1,dash:"dot"}}]}:{})});
    const basePrice=yes&&Number(yes.sensors)>0&&investment!=null?Number(investment)/Number(yes.sensors):null;
    const reduction=basePrice&&be!=null?100*(1-Number(be)/basePrice):null;
    const thresholdNote=be==null?"No se ha calculado un punto de equilibrio interpretable.":Number(be)<0?"Un umbral negativo implica que ni una instalación gratuita cubriría el mantenimiento bajo estas políticas.":`Umbral teórico: ${money(be)} por sensor.${basePrice!=null?` Frente a ${money(basePrice)} de instalación base, requiere ${fmt(reduction,1)}% de reducción.`:""} No representa una oferta de mercado. Políticas fijas; reoptimizar es un análisis distinto.`;
    $("sensitivity-note").textContent=`${sen.interpretation||sen.note||""} ${thresholdNote}`.trim();
    const partialSorted=pol.slice().sort((x,y)=>Number(val(x,"sensors","n_sensors"))-Number(val(y,"sensors","n_sensors")));
    plot("partial-chart",partialSorted.length?[{type:"scatter",mode:"lines+markers",name:"Coste anual equivalente",x:partialSorted.map(r=>val(r,"sensors","n_sensors")),y:partialSorted.map(r=>annualTotal(r)),marker:{size:7,color:green},line:{color:green,width:2},hovertemplate:"%{x} sensores<br>%{y:,.2f} €/año<extra></extra>"}]:[],{xaxis:{title:"Sensores instalados",gridcolor:"#edf1e8"},yaxis:{title:"€/año",gridcolor:"#edf1e8"}});
    const rank=arr(a.ranking||a.sensor_ranking||data.partial_sensors?.ranking);
    $("ranking-description").textContent=a.ranking_note||"Ranking orientativo por valor informativo y riesgo; no es una solución globalmente óptima.";
    const inv=invMap();
    table("ranking-table",["Prioridad","Contenedor","Ubicación","Índice / ahorro","Riesgo"],rank.slice(0,30).map((r,i)=>[fmt(val(r,"rank","ranking")??i+1),`<strong>${esc(r.id)}</strong>`,esc(inv.get(r.id)?.ubicacion||r.ubicacion),fmt(val(r,"score","value","expected_saving","marginal_value"),3),pct(val(r,"risk","p_defer","overflow_probability"))]));
  }
  function downloadRoute(){
    if(!currentRoute)return;const inv=invMap(),rows=routeContainers(currentRoute),visited=new Set(routeStops(currentRoute).map(s=>s.id));
    const lines=[["Fecha","Escenario","Residuo","Viaje","Orden","Contenedor","Barrio","Llegada","Fin servicio","Kg esperados","Estado","Motivo"]];
    arr(currentRoute.trips).forEach((trip,i)=>{
      const idx=val(trip,"index","trip")??i+1;
      lines.push(["2026-11-23",currentKey.slice(0,2),currentKey.slice(3),idx,0,"BASE","Guadalcacín",hour(trip.start_min),hour(trip.start_min),0,"Salida",""]);
      arr(trip.stops).forEach((stop,j)=>lines.push(["2026-11-23",currentKey.slice(0,2),currentKey.slice(3),idx,val(stop,"order","sequence")??j+1,stop.id,inv.get(stop.id)?.barrio||"",hour(val(stop,"arrival_min","service_start_min")),hour(stop.service_end_min),stop.kg_expected,"Recoger",""]));
      lines.push(["2026-11-23",currentKey.slice(0,2),currentKey.slice(3),idx,arr(trip.stops).length+1,"BASE","Guadalcacín",hour(trip.return_min),hour(trip.end_min),trip.kg_expected,"Retorno y descarga",""]);
    });
    rows.filter(r=>!visited.has(r.id)).forEach(r=>lines.push(["2026-11-23",currentKey.slice(0,2),currentKey.slice(3),"","",r.id,inv.get(r.id)?.barrio||"","","",r.kg_expected,"Aplazado",reasonLabel(val(r,"defer_reason","reason","motivo"))]));
    const csv="\uFEFF"+lines.map(row=>row.map(cell=>`"${String(cell??"").replace(/"/g,'""')}"`).join(";")).join("\r\n");
    const blob=new Blob([csv],{type:"text/csv;charset=utf-8"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=`hoja_ruta_${currentKey}_2026-11-23.csv`;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
  }
  async function boot(){
    try{
      const res=await fetch("data/app.json",{cache:"no-store"});if(!res.ok)throw new Error(`No se puede cargar data/app.json (HTTP ${res.status}). Ejecute el pipeline antes de abrir la aplicación.`);data=await res.json();
      if(!data.routes||!inventory().length)throw new Error("El archivo de resultados no cumple el contrato del frontend: faltan rutas o inventario.");
      $("loading").hidden=true;$("application").hidden=false;
      initMap();renderOperations();renderHistory();renderModel();renderEconomics();
      $("run-label").textContent=`Resultados precalculados${data.metadata?.generated_at?` · ${data.metadata.generated_at.slice(0,10)}`:""} · Sin consultas externas`;
      document.querySelectorAll(".nav-item").forEach(btn=>btn.addEventListener("click",()=>setView(btn.dataset.view)));
      $("scenario-select").addEventListener("change",renderOperations);$("waste-select").addEventListener("change",renderOperations);$("confusion-waste").addEventListener("change",renderConfusion);
      $("download-route").addEventListener("click",downloadRoute);$("print-route").addEventListener("click",()=>window.print());$("fit-map").addEventListener("click",()=>{if(map&&mapBounds)map.fitBounds(mapBounds,{padding:[35,30]});});
      document.addEventListener("click",event=>{const target=event.target.closest("[data-focus-id]");if(target&&map){const marker=markerById.get(target.dataset.focusId);if(marker){map.setView(marker.getLatLng(),Math.max(map.getZoom(),14),{animate:false});marker.openPopup();$("map").scrollIntoView({block:"center",behavior:"smooth"});}}});
      window.addEventListener("hashchange",()=>setView(location.hash.slice(1)));setView(location.hash.slice(1)||"operaciones");
      window.MadreCoraje={getData:()=>data,getCurrentRoute:()=>currentRoute,select:(scenario,waste)=>{$("scenario-select").value=scenario;$("waste-select").value=waste;renderOperations();},navigate:setView};
    }catch(error){$("loading").hidden=true;$("error").hidden=false;$("error").textContent=`No se ha podido abrir el proyecto.\n${error.message}\nInicie el servidor local con iniciar_app.bat; no abra index.html mediante file://.`;console.error(error);}
  }
  boot();
})();
