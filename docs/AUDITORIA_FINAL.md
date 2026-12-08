# Auditoría final

Auditoría de cifras, implementación y entrega final realizada el 8 de diciembre de 2026. Fuentes: outputs/results.json y frontend/data/app.json idénticos; outputs/final_audit.json; outputs/qa_report.json; matriz de requisitos y documentación matemática.

Se reconciliaron diagnóstico 2025, cuatro rutas, pesos físicos/censura, MAE, matriz de confusión, costes anuales y sensibilidad. Corrección efectiva: reasonable_price_crossing ahora exige ±50% del precio base; un precio positivo de indiferencia no se confunde con un cambio moderado. Se añadieron rejillas contables acotadas sin reajustar modelos ni resimular el año.

Se conservó baseline como decisión interna previa al holdout. Se verificó aislamiento de sensores y estado independiente entre políticas. Cuatro rutas factibles, con reserva completa por parada, viajes sucesivos y descarga entre viajes; ningún certificado de óptimo global. El detalle de restricciones y pruebas está en los informes automáticos, no se presume a partir de capturas.

54 pruebas Python superadas. Navegador Chrome real: aplicación local y Pages, cuatro soluciones y descargas, navegación, errores, móvil e impresión. Documentos Office exportados a PDF e inspeccionados página a página. Publicación de frontend y código propio autorizada por la solicitud final; originales docentes excluidos. Limpieza solo de cachés, logs y paquetes antiguos identificados, con rutas resueltas dentro del proyecto; originales, datos útiles, entorno y evidencias conservados.

Recomendación: sin sensores con costes centrales simulados. Ahorro operativo 2.645,06 €/año frente a CAE 4.914 €/año; sobrecoste neto 2.268,94 €. Ningún subconjunto evaluado supera cero sensores. Sensibilidad robusta en los rangos moderados explorados; equilibrio teórico exigente, sin inventar un cambio razonable ni precio de mercado. Q6.01 se cierra con esta interpretación expresamente autorizada en el prompt final. No se implementa bootstrap paramétrico completo opcional.

Presentación UAX editable de nueve diapositivas, guion 7+3 minutos y tres ponentes, 20 preguntas y hoja de enlaces. Ensayo humano pendiente: no se presenta la estimación de palabras como cronometraje real. Estado y comandos exactos en ../FINAL_STATUS.md.

El segundo despliegue detectó latencia de visibilidad de artefactos en GitHub: la subida finalizaba, pero la consulta inmediata devolvía cero artefactos. El workflow separa preparación y despliegue y comprueba visibilidad antes de desplegar. La comparación del JSON público y local se realiza también como estructura JSON: Git normaliza CRLF/LF, sin alterar los resultados.
