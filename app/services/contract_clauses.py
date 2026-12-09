from typing import List, Tuple


def build_contract_clauses(
    city: str,
    address: str,
    email: str,
    phone: str,
    consultant_city: str,
    platform_name: str = "HIDRION",
    consultant_email: str = "falarcon.apps2024@gmail.com",
    consultant_phone: str = "+57 312 4812295",
) -> List[Tuple[str, str]]:
    """Retorna el clausulado jurídico integral y vigente bajo legislación colombiana."""
    return [
        (
            "CLÁUSULA PRIMERA — OBJETO DEL CONTRATO",
            f"EL CONTRATISTA se obliga para con EL CONTRATANTE, con plena autonomía técnica y administrativa, a prestar los servicios profesionales de diseño, "
            f"parametrización, despliegue en nube, soporte técnico continuo y suministro bajo modalidad Software as a Service (SaaS) de la plataforma {platform_name}, "
            f"estructurada bajo 5 macroprocesos: (1) Dirección Estratégica: tableros de telemetría, reportería gerencial y KPIs; (2) Comercial y Marketing: portal web "
            f"institucional, catastro de suscriptores, PQRS y notificaciones automatizadas vía Telegram/n8n; (3) Administrativo, Abastecimiento y Talento Humano: compras, "
            f"almacén/repuestos y cuadrillas; (4) Financiero y Contable: facturación periódica, recargos, cartera e integración API bidireccional con ALEGRA; y "
            f"(5) Operativo Misional: PWA Móvil 100% Offline-First para lecturas en campo con foto-evidencia, PTAP y órdenes de corte/reconexión.",
        ),
        (
            "CLÁUSULA SEGUNDA — PROPIEDAD INTELECTUAL Y SOBERANÍA DE DATOS",
            "El software, código fuente, arquitectura, diseños y algoritmos son propiedad exclusiva e inalienable del Ing. Fabián Andrés Alarcón Chávez (Decisión "
            "Andina 351 de 1993, Art. 23, y Ley 23 de 1982). EL CONTRATANTE accede a la plataforma mediante licencia de uso SaaS temporal, no exclusiva e "
            "intransferible durante la vigencia contractual, sin cesión patrimonial ni entrega de código fuente. Todos los datos de suscriptores e históricos "
            "pertenecen exclusivamente al CONTRATANTE, quien podrá descargar respaldos de forma autónoma desde el módulo de exportación en formato abierto estándar (SQL/CSV/XLSX) sin condicionamiento a paz y salvo.",
        ),
        (
            "CLÁUSULA TERCERA — EXCLUSIÓN DE SERVICIOS TIC PROPIOS DE LA ENTIDAD",
            "El presente contrato no constituye outsourcing integral del área TIC del CONTRATANTE. Quedan excluidos: (a) el soporte técnico o mantenimiento físico/lógico "
            "de computadores, impresoras, servidores locales, redes LAN/WiFi o periféricos; y (b) el licenciamiento o soporte de sistemas operativos, antivirus, "
            "suites ofimáticas o software de terceros ajeno a la plataforma suministrada.",
        ),
        (
            "CLÁUSULA CUARTA — DOMINIO WEB, HOSTING DEL PORTAL Y COSTOS DE TERCEROS",
            f"La remuneración pactada cubre únicamente los honorarios de ingeniería y operación SaaS de {platform_name}. Conforme a lo acordado entre las partes, "
            f"la adquisición, registro, titularidad, renovación y pago del dominio web institucional y del servicio de hosting para la página web corren por cuenta "
            f"exclusiva y directa del CONTRATANTE, conservando este su plena propiedad administrativa. Asimismo quedan excluidos almacenamiento nube adicional, "
            f"software biométrico, herramientas CAD/GIS y suscripciones externas (planes ALEGRA, pasarelas de pago o consumos excedentes de APIs).",
        ),
        (
            "CLÁUSULA QUINTA — INFRAESTRUCTURA, TOPES DE USO JUSTO Y ESCALAMIENTO",
            f"La plataforma {platform_name} operará en infraestructura VPS gestionada por EL CONTRATISTA hasta los siguientes topes mensuales dimensionados para escala "
            f"comunitaria: hasta 300 suscriptores activos, 5 usuarios concurrentes web, 3 terminales móviles, 15 GB SSD, 500 ejecuciones/consultas IA (LLMs) y "
            f"600 notificaciones Telegram/mes. No incluye alta disponibilidad multi-zona (HA) ni centros alternos de recuperación ante desastres (DRP). "
            f"Si la demanda supera estos topes, las partes concertarán su ampliación a precio de costo del proveedor o mediante anexo (Otro Sí).",
        ),
        (
            "CLÁUSULA SEXTA — PASARELAS DE PAGO Y COMERCIO ELECTRÓNICO",
            "En caso de habilitar botones de pago digital (PSE, corresponsales o tarjetas), EL CONTRATISTA se limita a la integración técnica vía API. En ningún "
            "caso asume tarifas de afiliación mercantil, comisiones por transacción, contracargos bancarios ni cargos de operadores de adquirencia.",
        ),
        (
            "CLÁUSULA SÉPTIMA — PLANTILLAS REFERENCIALES Y EXENCIÓN DE ASESORÍA LEGAL",
            "EL CONTRATISTA presta servicios de ingeniería de software y no ejerce asesoría jurídica, contable ni regulatoria. Los modelos de contratos de condiciones "
            "uniformes (CCU), avisos de cobro y actas preinstalados son plantillas referenciales; compete exclusivamente al CONTRATANTE su validación jurídica y "
            "regulatoria frente a la Ley 142 de 1994, la CRA, la SSPD y la DIAN.",
        ),
        (
            "CLÁUSULA OCTAVA — RÉGIMEN FISCAL, FORMA DE COBRO (DSE), PILA Y SUSPENSIÓN",
            "EL CONTRATISTA actúa como Persona Natural No Responsable de IVA (Parágrafo 3 del Art. 437 y Art. 616-2 del Estatuto Tributario — Tarifa 0% IVA). "
            "El canon mensual se cobrará mediante Cuenta de Cobro emitida dentro de los primeros cinco (5) días calendario de cada mes vencido, adjuntando RUT (Resp. 49) "
            "y soporte de aportes a Seguridad Social conforme a la normativa PILA vigente aplicable a trabajadores independientes, para que EL CONTRATANTE legalice el pago "
            "mediante Documento Soporte Electrónico (DSE - Resolución DIAN 000167 de 2021 y modificatorias) en Alegra. La mora superior a ocho (8) días calendario "
            "faculta al CONTRATISTA para suspender el acceso operativo web y sincronización PWA sin incumplimiento contractual, manteniendo activo el acceso solo para exportación autónoma de datos.",
        ),
        (
            "CLÁUSULA NOVENA — PROTECCIÓN DE DATOS Y TRANSMISIÓN INTERNACIONAL (LEY 1581 DE 2012)",
            "En cumplimiento de la Ley 1581 de 2012 (incluido su Art. 26) y el Decreto Único Reglamentario 1074 de 2015 (Arts. 2.2.2.25.5.1 y 2.2.2.25.5.2), "
            "EL CONTRATANTE actúa exclusivamente como Responsable del Tratamiento de los datos personales de sus suscriptores, y EL CONTRATISTA como Encargado del "
            "Tratamiento técnico (incluso cuando intervengan servicios cloud internacionales). Como Encargado, EL CONTRATISTA se obliga expresamente a: (1) tratar "
            "los datos únicamente según las finalidades autorizadas y la política del Responsable; (2) salvaguardar la seguridad de las bases mediante medidas técnicas "
            "y administrativas idóneas; y (3) guardar estricta confidencialidad y reserva.",
        ),
        (
            "CLÁUSULA DÉCIMA — ENTREGA A PRUEBAS (UAT), ACEPTACIÓN TÁCITA, NO RETRACTO Y CUMPLIMIENTO POR ENTREGA",
            f"Finalizado el Setup en el plazo estimado de cuatro (4) a cinco (5) semanas desde cumplidos los insumos del Acta de Inicio, EL CONTRATISTA notificará "
            f"por escrito la Entrega a Pruebas (UAT) con credenciales. Desde dicha notificación correrán quince (15) días hábiles improrrogables de validación: solo "
            f"fallas críticas bloqueantes reportadas por escrito suspenderán la aceptación mientras se corrigen; ajustes estéticos, alcances extra o demoras del "
            f"CONTRATANTE en entregar insumos/credenciales no retendrán el pago. Vencido el día hábil 15 sin objeciones críticas o iniciado el uso real —con plena "
            f"validez probatoria conforme a la Ley 527 de 1999 sobre mensajes de datos— quedará consolidada la Fecha de Puesta en Marcha: (1) EL CONTRATANTE pagará "
            f"el saldo del 50% del Setup ($1.400.000 COP) en cinco (5) días calendario; y (2) desde esa fecha iniciará el cómputo de los 36 meses y del primer canon. "
            f"Por tratarse de ingeniería B2B a la medida ya iniciada, no aplica derecho de retracto (Art. 47 núms. 2 y 3 Ley 1480/2011): si EL CONTRATANTE desiste "
            f"durante el Setup sin dolo o culpa grave probada del CONTRATISTA, el anticipo del 50% ($1.400.000 COP) no será reembolsable y remunerará el alistamiento "
            f"ejecutado. Entregada la plataforma conforme a la Cláusula Primera, la decisión unilateral del CONTRATANTE de no usarla no exime los pagos ni la permanencia.",
        ),
        (
            "CLÁUSULA DÉCIMA PRIMERA — SOPORTE (SLA), BOLSA MENSUAL Y FALLAS EXTERNAS",
            "Mientras el convenio esté activo se incluye mantenimiento correctivo y una bolsa mensual no acumulable de hasta cuatro (4) horas de ingeniería para "
            "ajustes operativos menores (tarifas, campos o reportes). EL CONTRATISTA garantiza respuesta menor a cuatro (4) horas hábiles en incidentes críticos en "
            "ciclo de facturación/sincronización y menor a veinticuatro (24) horas hábiles en soporte general. Se exonera de responsabilidad por fallas eléctricas "
            "locales, cobertura celular rural o caídas en terceros (Alegra, Telegram, VPS/APIs).",
        ),
        (
            "CLÁUSULA DÉCIMA SEGUNDA — CONGELAMIENTO DE ALCANCE, CONTROL DE CAMBIOS Y NO INJERENCIA DE TERCEROS",
            "El alcance técnico queda congelado en los 5 macroprocesos descritos en la Cláusula Primera y la Oferta aprobada. Cambios de criterio subjetivo, "
            "redefiniciones totales del proyecto, desistimiento funcional o solicitudes promovidas por terceros asesores o intervinientes posteriores a la firma no "
            "anulan ni suspenden la aceptación UAT ni obligan al reemplazo gratuito de lo desarrollado. Todo módulo nuevo, cambio estructural o integración extra "
            "superiores a las 4 horas/mes de ajustes menores requerirá solicitud escrita, cotización independiente y Otro Sí remunerado por separado.",
        ),
        (
            "CLÁUSULA DÉCIMA TERCERA — VERACIDAD Y DEPURACIÓN DE DATOS HISTÓRICOS",
            "EL CONTRATANTE es el único responsable de la exactitud, depuración y cuadre contable de cartera en los archivos históricos suministrados para migración inicial.",
        ),
        (
            "CLÁUSULA DÉCIMA CUARTA — PERMANENCIA, RESTITUCIÓN DE SUBSIDIO Y CLÁUSULA PENAL (ARTS. 1592 Y 1601 C.C.)",
            "El servicio recurrente tendrá permanencia mínima obligatoria de treinta y seis (36) meses contados desde la Fecha de Puesta en Marcha (Cláusula Décima), "
            "siendo vinculante para la junta actual y administraciones sucesoras. Las partes dejan constancia de que la ingeniería e implantación inicial de los cinco (5) "
            "macroprocesos equivale aproximadamente a 120 horas especializadas valoradas en Ocho Millones Quinientos Mil Pesos ($8.500.000 COP) según desglose técnico "
            "del Anexo de Oferta (M1: $1,5M · M2: $1,7M · M3: $1,25M · M4: $2,05M · M5: $2,0M), respecto del cual se otorgó subsidio comercial de $5.700.000 COP "
            "amortizable en los 36 meses pactando un Setup de $2.800.000 COP. En caso de terminación unilateral anticipada sin justa causa atribuible a dolo o "
            "culpa grave probada del CONTRATISTA: (a) cesará dicho subsidio comercial, debiendo restituirse el valor equivalente a Cinco Millones Setecientos Mil Pesos "
            "($5.700.000 COP); y (b) adicionalmente, conforme a los Arts. 1592 y 1600 del Código Civil, pagará a título de pena pecuniaria el cincuenta por ciento "
            "(50%) de los cánones mensuales pendientes para completar los 36 meses, sujetándose en todo caso al límite de proporcionalidad del Art. 1601 del Código Civil. "
            "El contrato, el acta de inicio y el estado de cuenta de liquidación prestarán mérito ejecutivo conforme al Art. 422 del Código General del Proceso (Ley 1564 de 2012).",
        ),
        (
            "CLÁUSULA DÉCIMA QUINTA — SEGURIDAD DE LA INFORMACIÓN Y OBLIGACIÓN DE MEDIOS (ART. 1604 C.C.)",
            "En ciberseguridad y continuidad, las obligaciones del CONTRATISTA son estrictamente de medios y no de resultado (Art. 1604 C.C.), aplicando cifrado en tránsito "
            "y copias diarias razonables. Ningún sistema conectado a Internet es invulnerable; ataques externos, ransomware, vulnerabilidades zero-day o conductas "
            "tipificadas en la Ley 1273 de 2009 ejecutadas por terceros constituyen fuerza mayor o hecho de un tercero (Art. 64 C.C.), exonerando de responsabilidad salvo dolo o culpa grave.",
        ),
        (
            "CLÁUSULA DÉCIMA SEXTA — RESPONSABILIDAD DE USUARIOS FINALES Y VECTORES DE RIESGO",
            "EL CONTRATANTE y sus usuarios responden exclusivamente por el resguardo de credenciales y dispositivos. Se exonera al CONTRATISTA por incidentes derivados "
            "de phishing, contraseñas compartidas/débiles, equipos locales con malware/software no licenciado o uso indebido por personal del CONTRATANTE.",
        ),
        (
            "CLÁUSULA DÉCIMA SÉPTIMA — EXCLUSIÓN DE PÓLIZAS, HOMOLOGACIONES, AUDITORÍAS Y REQUERIMIENTOS DE AUTORIDAD",
            f"El contrato no exige ni incluye constitución de pólizas (cumplimiento o ciberseguro), certificaciones (ISO 27001, SOC 2), auditorías externas, "
            f"pruebas de penetración ni habilitaciones regulatorias especiales (como Proveedor Tecnológico DIAN u homologaciones sectoriales), pues la facturación/DSE "
            f"tributaria descansa en el software contable ALEGRA contratado por EL CONTRATANTE; exigencias externas de esta índole no constituyen incumplimiento ni "
            f"justa causa de terminación anticipada sin restituciones y solo se atenderán mediante Otro Sí costeado por EL CONTRATANTE. El código fuente constituye "
            f"secreto empresarial protegido (Decisión Andina 486 Art. 260) no exigible por terceros. Ante mandato firme de autoridad competente (DIAN, SSPD, SIC o juez) "
            f"dirigido al CONTRATISTA como Encargado, se entregarán exclusivamente los datos del CONTRATANTE en formato abierto (SQL/CSV/XLSX), notificándole "
            f"previamente salvo reserva legal.",
        ),
        (
            "CLÁUSULA DÉCIMA OCTAVA — DESARROLLO ASISTIDO POR IA, MINIMIZACIÓN DE DATOS Y LLMs EXTERNOS",
            "Las partes autorizan el uso de herramientas de IA generativa y LLMs para codificación asistida, soporte y flujos automatizados (n8n/Python), aplicando "
            "criterios técnicos de minimización y seudonimización previa de datos personales sensibles cuando la operación no requiera identificadores plenos. "
            "EL CONTRATANTE reconoce que las políticas internas de proveedores externos de IA escapan al control del CONTRATISTA, quien obrará con debida diligencia técnica.",
        ),
        (
            "CLÁUSULA DÉCIMA NOVENA — LIMITACIÓN DE RESPONSABILIDAD PATRIMONIAL",
            "EL CONTRATISTA no responderá por lucro cesante ni daños indirectos o consecuenciales. Salvo dolo o culpa grave judicialmente declarados, la responsabilidad "
            "patrimonial máxima agregada del CONTRATISTA se limita al monto efectivamente pagado por canon mensual durante los tres (3) meses previos al evento.",
        ),
        (
            "CLÁUSULA VIGÉSIMA — DEPENDENCIA DE API DE ALEGRA Y CAMBIOS DE SOFTWARE CONTABLE",
            f"La sincronización contable de {platform_name} depende de la disponibilidad y políticas vigentes de la API de ALEGRA, correspondiendo al CONTRATANTE mantener "
            f"su plan activo y credenciales. Cambios unilaterales de ALEGRA o migración futura a otro software contable requieren nuevo acuerdo técnico y cotización aparte.",
        ),
        (
            "CLÁUSULA VIGÉSIMA PRIMERA — INTANGIBILIDAD Y CAMBIOS DE ADMINISTRACIÓN (ART. 1602 C.C.)",
            "Conforme al Art. 1602 del Código Civil, este contrato es ley para las partes y permanece inalterable ante relevos de Junta Directiva, Representante Legal, "
            "Asamblea o Revisor Fiscal. Ninguna administración futura podrá exigir requisitos documentales, pólizas o auditorías no pactadas aquí como condición de pago.",
        ),
        (
            "CLÁUSULA VIGÉSIMA SEGUNDA — REAJUSTE (IPC), PRÓRROGA, TERMINACIÓN Y FUERZA MAYOR PERSONAL",
            "El canon mensual ($490.000 COP) permanecerá congelado durante los primeros 12 meses de servicio; del mes 13 en adelante se reajustará anualmente según el "
            "IPC certificado por el DANE. Vencidos los 36 meses iniciales, se prorrogará por periodos de 12 meses salvo aviso escrito con 60 días calendario de antelación. "
            "La mora mayor a 30 días faculta la terminación por EL CONTRATISTA y exigibilidad de saldos/penalidad. Terminado el convenio por cualquier causa, "
            "EL CONTRATISTA mantendrá habilitado el módulo de exportación autónoma durante treinta (30) días calendario para respaldo final incondicional, vencidos "
            "los cuales ejecutará la purga definitiva del servidor (Art. 2.2.2.25.5.2 Decreto 1074/2015). Extracciones asistidas por fuera de la herramienta estándar se cotizarán aparte. "
            "Ante fuerza mayor prolongada (>30 días), incapacidad definitiva o fallecimiento del CONTRATISTA persona natural (Arts. 64 y 2062 C.C.), el contrato terminará "
            "de pleno derecho sin culpa, indemnización ni penalidad para las partes o herederos, cesando cánones futuros (liquidándose solo avance si ocurre en Setup pre-UAT) "
            "y garantizándose al CONTRATANTE acceso de descarga o entrega de su respaldo abierto (SQL/CSV/XLSX) por 30 días sin cesión de código fuente.",
        ),
        (
            "CLÁUSULA VIGÉSIMA TERCERA — NATURALEZA CIVIL/COMERCIAL, PRELACIÓN Y SOLUCIÓN DE CONTROVERSIAS (LEY 2220/2022)",
            "Este contrato es de naturaleza estrictamente comercial/civil independiente sin subordinación ni relación laboral alguna. En caso de discrepancia entre anexos, "
            "prevalece en orden: (1) Contrato, (2) Acta de Inicio y (3) Oferta Comercial. Toda diferencia se tramitará primero por arreglo directo (10 días hábiles) y "
            "luego mediante conciliación extrajudicial en derecho conforme a la Ley 2220 de 2022 antes de acudir a la jurisdicción ordinaria.",
        ),
        (
            "CLÁUSULA VIGÉSIMA CUARTA — DOMICILIO, NOTIFICACIONES Y VALIDEZ DE FIRMA FÍSICA Y ELECTRÓNICA",
            f"Domicilio contractual: {city}. Notificaciones Contratante: {address} · {email} · {phone}. Notificaciones Contratista: {consultant_city} · "
            f"{consultant_email} · {consultant_phone}. Las comunicaciones cursadas por estos canales tendrán plena validez conforme a la Ley 527 de 1999. Las partes "
            f"aceptan expresamente que este contrato y sus anexos podrán suscribirse válidamente mediante firma manuscrita en dos ejemplares o mediante firma electrónica "
            f"o digitalizada (incluida estampa gráfica) remitida desde los correos o líneas oficiales aquí declarados (Decreto 2364 de 2012, Decreto 1074 de 2015 y Art. 244 CGP).",
        ),
    ]


def build_contract_glossary() -> List[Tuple[str, str]]:
    """Retorna el glosario técnico, operativo y normativo en formato compacto para anexo interpretativo."""
    return [
        ("SaaS (Software as a Service)", "Acceso remoto a la aplicación en la nube por suscripción periódica sin venta ni cesión de código fuente."),
        ("API (Application Programming Interface)", "Interfaz de programación para intercambio seguro de datos con plataformas externas (p. ej., ALEGRA o pasarelas)."),
        ("PWA & Offline-First", "Aplicación Web Progresiva instalada en celular capaz de registrar lecturas sin internet y sincronizar al recuperar señal."),
        ("PTAP / PQRS / KPIs", "Planta de Tratamiento de Agua Potable (PTAP); Peticiones, Quejas, Reclamos y Solicitudes (PQRS); Indicadores Clave de Desempeño (KPIs)."),
        ("n8n / ALEGRA / Telegram", "Motor de flujos automatizados (n8n); software contable en la nube del cliente (ALEGRA); canal de notificaciones operativas (Telegram)."),
        ("IA / LLMs", "Inteligencia Artificial y Modelos Extensos de Lenguaje empleados bajo minimización de datos sensibles para soporte y automatizaciones."),
        ("VPS / SSD / HA / DRP", "Servidor Privado Virtual (VPS) con disco sólido (SSD); Alta Disponibilidad multizona (HA) y Recuperación ante Desastres (DRP) excluidos de tarifa base."),
        ("TIC / LAN / WiFi / CAD / GIS", "Tecnologías de Información y Comunicaciones (TIC); redes locales cableadas/inalámbricas (LAN/WiFi); software externo de planos o mapas (CAD/GIS)."),
        ("PSE / Adquirencia / Contracargo", "Pagos Seguros en Línea (PSE); servicios bancarios recaudadores y reversiones de pago iniciadas por titulares ante su banco."),
        ("CCU / Ley 142 / CRA / SSPD", "Contrato de Condiciones Uniformes (CCU), Ley 142/1994 de Servicios Públicos, Comisión de Regulación (CRA) y Superintendencia (SSPD)."),
        ("DSE / DIAN / RUT (49) / PILA", "Documento Soporte Electrónico en compras a no obligados a facturar (Res. DIAN 000167/2021); RUT No Responsable de IVA (49); Planilla de Seguridad Social (PILA)."),
        ("UAT (User Acceptance Testing)", "Pruebas de Aceptación de Usuario con credenciales reales para verificar funcionalidad operativa antes de la Puesta en Marcha."),
        ("SLA (Service Level Agreement)", "Acuerdo de Nivel de Servicio con tiempos objetivos de atención en horario hábil (<4h críticos / <24h soporte general)."),
        ("SQL / CSV / XLSX", "Formatos abiertos estándar de bases de datos y hojas de cálculo para exportación autónoma de la información del cliente."),
        ("Ransomware / Zero-Day / Phishing / TLS", "Secuestro malicioso de archivos (ransomware), fallas recién descubiertas (zero-day), engaño de credenciales (phishing) y cifrado en tránsito (TLS/SSL)."),
        ("IPC / DANE", "Índice de Precios al Consumidor certificado por el Departamento Administrativo Nacional de Estadística (DANE) para reajuste anual."),
    ]
