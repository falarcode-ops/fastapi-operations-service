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
            f"EL CONTRATISTA se obliga para con EL CONTRATANTE a prestar los servicios profesionales de diseño, desarrollo, parametrización, despliegue en nube, "
            f"soporte técnico y suministro bajo modalidad SaaS de la plataforma {platform_name} estructurada bajo 5 macroprocesos: (1) Dirección Estratégica: tableros "
            f"de telemetría, reportería gerencial y KPIs; (2) Comercial y Marketing: portal web institucional, catastro de suscriptores, PQRS y notificaciones "
            f"automatizadas vía Telegram/n8n; (3) Administrativo, Abastecimiento y Talento Humano: control de compras, almacén/repuestos y gestión de cuadrillas; "
            f"(4) Financiero y Contable: facturación masiva periódica, recargos, cartera e integración bidireccional API con software contable ALEGRA; "
            f"y (5) Operativo Misional: PWA Móvil 100% Offline-First para toma de lecturas en campo con foto-evidencia de medidor y órdenes de corte/reconexión.",
        ),
        (
            "CLÁUSULA SEGUNDA — PROPIEDAD INTELECTUAL Y RÉGIMEN DE DATOS",
            "El software, código fuente, arquitectura, diseño y algoritmos son propiedad exclusiva e inalienable del Ing. Fabián Andrés Alarcón Chávez (Decisión "
            "Andina 351 de 1993, Art. 23, y Ley 23 de 1982). EL CONTRATANTE accede a la plataforma como servicio tecnológico temporal, no exclusivo e intransferible "
            "durante la vigencia del contrato. Todos los datos de suscriptores e información ingresada pertenecen en su totalidad al CONTRATANTE. A la terminación, "
            "se entregará volcado íntegro en formato abierto estándar (SQL/CSV) condicionado al paz y salvo financiero integral.",
        ),
        (
            "CLÁUSULA TERCERA — EXCLUSIÓN DE SERVICIOS TIC PROPIOS DE LA ENTIDAD",
            "El presente contrato no constituye outsourcing integral del departamento de TIC del CONTRATANTE. Quedan expresamente excluidos: (a) El soporte técnico, "
            "mantenimiento físico o lógico de computadores, portátiles, impresoras, servidores locales, redes LAN/WiFi o periféricos del CONTRATANTE; (b) El licenciamiento "
            "o configuración de sistemas operativos, antivirus, suites ofimáticas o software de terceros ajeno a la plataforma suministrada.",
        ),
        (
            "CLÁUSULA CUARTA — DOMINIO WEB, HOSTING DEL PORTAL WEB Y EXCLUSIÓN DE COSTOS DE TERCEROS",
            f"La remuneración pactada cubre únicamente los honorarios profesionales y la operación técnica en la nube de la plataforma SaaS {platform_name}. "
            f"La adquisición, registro, renovación, titularidad y pago del dominio web institucional y del servicio de hosting destinado a alojar la página web institucional "
            f"serán asumidos íntegramente y de forma directa por EL CONTRATANTE, quedando expresamente excluidos del valor del Setup y del canon mensual. Igualmente quedan excluidos "
            f"de la remuneración y no obligan al CONTRATISTA: almacenamiento adicional en nube, software biométrico o de control de personal, software especializado "
            f"de ingeniería/diseño (CAD/GIS) ni suscripciones a software externo (planes de software contable Alegra, pasarelas de pago ni cargos por consumo excedente de APIs de terceros).",
        ),
        (
            "CLÁUSULA QUINTA — INFRAESTRUCTURA DE LA PLATAFORMA, ALMACENAMIENTO Y ESCALAMIENTO POR SOBRECUPOS",
            f"La plataforma SaaS {platform_name} operará en la infraestructura de servidor gestionada por EL CONTRATISTA bajo el canon mensual, comprendiendo alojamiento "
            f"en servidor VPS hasta 15 GB SSD (hasta 300 suscriptores, 5 usuarios concurrentes web y 3 móviles). No incluye arquitecturas de alta disponibilidad (HA), "
            f"almacenamiento redundante multi-zona, replicación en caliente ni centros de datos alternos de recuperación ante desastres (DRP). Si la demanda operativa o padrón "
            f"del CONTRATANTE superare dichos parámetros de capacidad, el escalamiento de recursos (servidor VPS, almacenamiento SSD o consumo extraordinario de APIs/LLMs) "
            f"se trasladará a precio de costo de proveedor sin que EL CONTRATISTA deba asumirlo a costo propio. Requerimientos adicionales de contingencia se cotizarán mediante Otro Sí.",
        ),
        (
            "CLÁUSULA SEXTA — PASARELAS DE PAGO Y COMERCIO ELECTRÓNICO",
            "Cuando el servicio incorpore botones de pago digital (PSE, corresponsales, tarjetas), EL CONTRATISTA se limita estrictamente a la integración técnica del flujo "
            "informático. En ningún caso asume comisiones porcentuales o fijas por transacción, tarifas de afiliación mercantil, contracargos bancarios ni cargos de "
            "plataformas de comercio electrónico, los cuales serán asumidos íntegramente por EL CONTRATANTE.",
        ),
        (
            "CLÁUSULA SÉPTIMA — NATURALEZA DE PLANTILLAS Y EXENCIÓN DE ASESORÍA LEGAL",
            "EL CONTRATISTA ejecuta servicios de ingeniería de software y no provee asesoría jurídica, contable ni regulatoria. Todos los modelos de contratos (CCU), "
            "facturas, actas y comunicaciones emitidas son plantillas referenciales. Corresponde exclusivamente al CONTRATANTE someterlos a la revisión de sus asesores "
            "jurídicos para garantizar cumplimiento ante la SSPD, CRA y DIAN, exonerando al CONTRATISTA de cualquier litigio o sanción administrativa.",
        ),
        (
            "CLÁUSULA OCTAVA — FACTURACIÓN, SUSPENSIÓN POR MORA Y RETENCIÓN DE DATOS",
            "El canon mensual se cobrará mediante Cuenta de Cobro emitida los primeros 5 días de cada mes vencido. Una mora superior a 8 días calendario faculta al "
            "CONTRATISTA para suspender técnicamente el acceso a la plataforma web y la sincronización de la PWA móvil sin incurrir en incumplimiento. La entrega de "
            "copias de respaldo al cierre de la relación exige encontrarse a paz y salvo integral por todo concepto contractual.",
        ),
        (
            "CLÁUSULA NOVENA — TRATAMIENTO DE DATOS PERSONALES (LEY 1581 DE 2012)",
            "De conformidad con la Ley 1581 de 2012 y el Decreto 1074 de 2015, EL CONTRATANTE ostenta la calidad legal exclusiva de Responsable del Tratamiento de los datos "
            "personales de sus suscriptores, siendo responsable de obtener las debidas autorizaciones previas e informadas. EL CONTRATISTA actúa única y exclusivamente "
            "como Encargado del Tratamiento técnico por cuenta y bajo directriz del CONTRATANTE.",
        ),
        (
            "CLÁUSULA DÉCIMA — CUMPLIMIENTO DEL DESARROLLO, ACEPTACIÓN (UAT), PAGO DEL SALDO 50% E INICIO DE MENSUALIDADES",
            f"La fase de desarrollo y parametrización (Setup) se entenderá formalmente cumplida cuando EL CONTRATISTA despliegue la plataforma {platform_name} con los cinco (5) "
            f"macroprocesos de la Cláusula Primera operativos y notifique por escrito la Entrega a Pruebas (UAT) con credenciales de acceso. A partir de dicha notificación correrá "
            f"un plazo único e improrrogable de quince (15) días hábiles para validación. Únicamente las fallas críticas bloqueantes que impidan la operación esencial de un "
            f"macroproceso pactado, reportadas y evidenciadas por escrito dentro de dicho plazo, suspenderán la aceptación mientras se corrigen. En ningún caso constituirán causal "
            f"para rechazar la entrega ni retener el pago del 50% restante del Setup: (a) ajustes estéticos o preferencias menores; (b) requerimientos fuera del alcance pactado; ni "
            f"(c) demoras atribuibles al CONTRATANTE en entrega de datos históricos, credenciales de terceros (Alegra/dominio/hosting) o falta de ejecución de pruebas. Producida la "
            f"aceptación expresa, la Aceptación Tácita (vencido el día hábil 15 sin reporte de fallas críticas bloqueantes) o el inicio del uso operativo real de la plataforma —lo que "
            f"ocurra primero—, se consolidará la Fecha de Puesta en Marcha: (1) EL CONTRATANTE deberá pagar el saldo del 50% restante del Setup ($1.400.000 COP) dentro de los cinco (5) "
            f"días calendario siguientes a la emisión de la respectiva Cuenta de Cobro, sin derecho a retención; y (2) a partir de esa misma Fecha de Puesta en Marcha comenzará a causarse "
            f"la primera mensualidad del canon SaaS ($490.000 COP/mes, liquidada de forma proporcional por días si no coincide con el primer día del mes calendario) y el cómputo de los "
            f"36 meses de vigencia, facturándose conforme a la Cláusula Octava.",
        ),
        (
            "CLÁUSULA DÉCIMA PRIMERA — DISPONIBILIDAD (SLA) Y EXCLUSIÓN DE FALLAS EXTERNAS",
            "Se garantiza soporte técnico continuo con atención < 24h hábiles. Se exonera de responsabilidad al CONTRATISTA por indisponibilidad derivada de: "
            "fallas de fluido eléctrico local, caídas de cobertura de telefonía celular rural de los operadores móviles o interrupciones en APIs e infraestructura de terceros (Alegra, Meta, proveedor de hosting/VPS).",
        ),
        (
            "CLÁUSULA DÉCIMA SEGUNDA — CONTROL DE CAMBIOS Y DESARROLLOS EXTRA (OTRO SÍ)",
            "Todo requerimiento, reporte complementario o funcionalidad adicional que exceda los 5 macroprocesos pactados deberá tramitarse mediante solicitud escrita, "
            "valorarse por bolsa de horas de desarrollo y formalizarse mediante anexo bilateral (Otro Sí).",
        ),
        (
            "CLÁUSULA DÉCIMA TERCERA — FIDELIDAD Y DEPURACIÓN DE DATOS HISTÓRICOS",
            "EL CONTRATANTE asume la responsabilidad total y exclusiva respecto a la veracidad, cuadre de saldos y depuración de la información histórica suministrada "
            "en hojas de cálculo o bases de datos previas para la migración inicial del catastro.",
        ),
        (
            "CLÁUSULA DÉCIMA CUARTA — PERMANENCIA, VIGENCIA Y CLÁUSULA PENAL (ART. 1592 C.C.)",
            "La vigencia mínima obligatoria del presente contrato es de 36 meses a partir del acta de inicio, vinculante a directivas actuales y sucesoras. "
            "En caso de terminación anticipada unilateral sin justa causa imputable a dolo o culpa grave del CONTRATISTA, EL CONTRATANTE pagará como cláusula penal "
            "(Art. 1592 del Código Civil): (a) Reliquidación del Setup a tarifa comercial no subsidiada ($5.700.000 COP) deduciendo lo abonado; y (b) El 50% de las mensualidades "
            "restantes del periodo contractual. Las obligaciones dinerarias aquí pactadas son claras, expresas y exigibles y prestan mérito ejecutivo conforme al Art. 422 del Código General del Proceso (Ley 1564 de 2012).",
        ),
        (
            "CLÁUSULA DÉCIMA QUINTA — SEGURIDAD DE LA INFORMACIÓN, OBLIGACIÓN DE MEDIOS Y EXENCIÓN POR CIBERATAQUES",
            "En materia de seguridad informática, protección de datos y continuidad tecnológica, las obligaciones del CONTRATISTA son estrictamente de medios y no de resultado "
            "(Art. 1604 del Código Civil), comprometiéndose a aplicar prácticas razonables de resguardo acordes al alcance del servicio. Las partes reconocen que ningún sistema "
            "informático conectado a redes públicas es absolutamente invulnerable; en consecuencia, EL CONTRATISTA no garantiza inmunidad absoluta contra ciberataques, accesos abusivos, "
            "ransomware, denegación de servicio, vulnerabilidades de día cero (zero-day) en librerías o servidores de terceros, ni contra el hurto, alteración o filtración ilícita "
            "de información ejecutada por terceros (delitos informáticos tipificados en la Ley 1273 de 2009). Dichos eventos constituyen hechos de terceros y/o fuerza mayor o caso fortuito "
            "(Art. 64 del Código Civil), eximiendo de responsabilidad civil, comercial o administrativa al CONTRATISTA salvo dolo o culpa grave judicialmente probados.",
        ),
        (
            "CLÁUSULA DÉCIMA SEXTA — RESPONSABILIDAD DE USUARIOS FINALES Y GESTIÓN DE VECTORES DE RIESGO",
            "EL CONTRATANTE y su personal autorizado son responsables exclusivos de la custodia de credenciales, contraseñas, dispositivos de acceso y uso adecuado de la plataforma. "
            "Las partes reconocen expresamente que los usuarios finales, sus equipos y sus prácticas operativas constituyen vectores de riesgo informático. EL CONTRATISTA queda totalmente "
            "exonerado de responsabilidad por incidentes de seguridad, pérdida, exposición o alteración de datos originados en: (a) ingeniería social, phishing, smishing o suplantación "
            "dirigida a usuarios del CONTRATANTE; (b) contraseñas débiles, compartidas o reveladas; (c) computadores, celulares o redes locales infectados con malware o software no licenciado; "
            "o (d) uso negligente, indebido o no autorizado de las herramientas y datos suministrados.",
        ),
        (
            "CLÁUSULA DÉCIMA SÉPTIMA — EXCLUSIÓN EXPRESA DE PÓLIZAS, CERTIFICACIONES Y ACREDITACIONES",
            "La remuneración y el alcance técnico del presente contrato no incluyen la expedición, constitución ni renovación de pólizas de seguros o garantías de ninguna índole "
            "(cumplimiento, calidad del servicio, responsabilidad civil extracontractual ni pólizas de riesgo cibernético o ciberseguro). Asimismo, el servicio no incluye ni presume "
            "certificaciones de estándares internacionales o de seguridad (como ISO/IEC 27001, SOC 2 u otros marcos certificables), acreditaciones técnicas, auditorías externas ni pruebas "
            "de penetración (pentesting) por terceros. Cualquier póliza o certificación exigida por EL CONTRATANTE será asumida exclusivamente por este o cotizada aparte mediante Otro Sí.",
        ),
        (
            "CLÁUSULA DÉCIMA OCTAVA — METODOLOGÍA DE DESARROLLO ASISTIDO POR IA (VIBE CODING) E INGESTA EN LLMs",
            "Para optimizar tiempos de entrega y costos operativos, las partes reconocen y aceptan que el diseño, codificación, mantenimiento evolutivo y automatización de procesos "
            "(n8n/Python) se ejecutan mediante herramientas de Inteligencia Artificial generativa y métodos ágiles de desarrollo asistido por IA (Vibe Coding), bajo supervisión técnica "
            "del CONTRATISTA y validación funcional conjunta en etapa UAT. Como requerimiento técnico indispensable para dichas labores, la información operativa suministrada por "
            "EL CONTRATANTE podrá ser procesada en como mínimo un Modelo de Lenguaje de Gran Escala (LLM), otorgando EL CONTRATANTE su autorización expresa, libre e informada. "
            "EL CONTRATISTA actuará con debida diligencia técnica, pero las políticas de almacenamiento, tratamiento o gobernanza de las empresas proveedoras de dichos modelos de IA "
            "escapan por completo a su control y custodia, exonerándolo de toda responsabilidad por actuaciones, fallas o brechas de tales terceros proveedores.",
        ),
        (
            "CLÁUSULA DÉCIMA NOVENA — LIMITACIÓN INTEGRAL DE RESPONSABILIDAD PATRIMONIAL",
            "En ningún evento EL CONTRATISTA será responsable por daños indirectos, incidentales, punitivos o consecuenciales, pérdida de ingresos, interrupción operativa ni lucro cesante "
            "derivados de riesgos inherentes a la operación tecnológica o del uso de la plataforma. En caso de declararse judicialmente responsabilidad directa imputable al CONTRATISTA, "
            "el monto máximo agregado de indemnización por todo concepto no excederá la suma efectivamente pagada por EL CONTRATANTE por concepto de canon mensual durante los tres (3) meses "
            "inmediatamente anteriores al hecho generador.",
        ),
        (
            "CLÁUSULA VIGÉSIMA — DEPENDENCIA DE API DE ALEGRA, CAMBIO DE SOFTWARE Y GESTIÓN ANTE TERCEROS",
            f"La operación e interoperabilidad de los servicios financieros y contables automatizados de {platform_name} están estrictamente sujetas a la disponibilidad técnica, "
            f"permisos de acceso, límites de consumo y políticas vigentes de la API del software contable ALEGRA. Si en el futuro ALEGRA modifica sus políticas, restringe permisos, "
            f"impone cargos adicionales, limita o suspende el acceso a su API, dichas decisiones escapan por completo al control y responsabilidad del CONTRATISTA, sin que ello "
            f"constituya incumplimiento contractual. Asimismo, si EL CONTRATANTE decide cambiar de software contable a futuro, la disponibilidad de las funciones integradas podrá verse "
            f"limitada o interrumpida; cualquier integración futura con otra plataforma contable o sistema de terceros de cualquier naturaleza queda sujeta a factibilidad técnica y "
            f"constituye una contratación independiente y separada del presente contrato, requiriendo una nueva cotización y acuerdo comercial. EL CONTRATISTA no realiza gestiones "
            f"administrativas, comerciales, de soporte ni trámites de habilitación directa ante ALEGRA ni ante ningún tercero; corresponde exclusivamente al CONTRATANTE mantener activo "
            f"su plan con acceso a API, suministrar credenciales vigentes y tramitar directamente cualquier requerimiento ante dichos proveedores.",
        ),
        (
            "CLÁUSULA VIGÉSIMA PRIMERA — INTANGIBILIDAD CONTRACTUAL, CAMBIOS DE ADMINISTRACIÓN Y PROHIBICIÓN DE EXIGENCIAS NO PACTADAS (ART. 1602 C.C.)",
            "En virtud del principio de fuerza vinculante de los contratos (Art. 1602 del Código Civil), el presente acuerdo constituye ley para las partes y permanece inalterable "
            "ante cualquier cambio de Junta Directiva, Representante Legal, Asamblea de Suscriptores, Revisor Fiscal o administración del CONTRATANTE. Las condiciones técnicas, operativas, "
            "económicas e idoneidad profesional del CONTRATISTA se entienden evaluadas y aceptadas de manera definitiva con la suscripción de este contrato. En consecuencia, ninguna "
            "administración presente o futura podrá imponer unilateralmente requisitos, entregables ni cargas documentales no pactadas expresamente aquí —incluyendo, sin limitarse a, "
            "auditorías externas, pólizas, certificaciones, acreditaciones, hojas de vida, títulos, soportes de experiencia o documentación adicional del contratista o su equipo— como "
            "condición para continuar la ejecución o efectuar los pagos. La negativa del CONTRATISTA a atender exigencias no contempladas en este contrato no constituye incumplimiento, "
            "no faculta al CONTRATANTE para retener o suspender el pago del canon mensual ni configura justa causa de terminación anticipada; cualquier terminación fundada en tales "
            "pretensiones activará de pleno derecho la Cláusula Penal de la Cláusula Décima Cuarta.",
        ),
        (
            "CLÁUSULA VIGÉSIMA SEGUNDA — REAJUSTE ANUAL (IPC), PRÓRROGA AUTOMÁTICA Y TERMINACIÓN DEL CONTRATO",
            "El canon mensual permanecerá fijo durante los primeros doce (12) meses de ejecución; a partir del mes trece (13) y en cada anualidad subsiguiente, se reajustará "
            "automáticamente en un porcentaje equivalente a la variación del Índice de Precios al Consumidor (IPC) del año inmediatamente anterior certificado por el DANE. "
            "Vencido el plazo inicial de treinta y seis (36) meses, el contrato se prorrogará automáticamente por periodos sucesivos de doce (12) meses bajo las mismas condiciones, "
            "salvo que cualquiera de las partes notifique por escrito su intención de no renovarlo con al menos sesenta (60) días calendario de antelación a la fecha de vencimiento. "
            "Serán causales de terminación: (a) vencimiento del plazo con preaviso oportuno; (b) mutuo acuerdo escrito; o (c) incumplimiento grave o mora en el pago superior a "
            "treinta (30) días calendario, caso en el cual EL CONTRATISTA podrá dar por terminado el contrato y hacer exigibles los saldos adeudados y la Cláusula Penal. "
            "A la terminación y previo paz y salvo financiero integral, EL CONTRATANTE dispondrá de quince (15) días hábiles para recibir el volcado de sus datos (SQL/CSV); "
            "vencidos treinta (30) días calendario desde la terminación, EL CONTRATISTA queda facultado para desactivar la instancia y eliminar definitivamente los datos del servidor sin responsabilidad posterior.",
        ),
        (
            "CLÁUSULA VIGÉSIMA TERCERA — DOMICILIO CONTRACTUAL Y NOTIFICACIONES",
            f"Para efectos legales las partes fijan domicilio en {city}. Notificaciones Contratante: {address} · {email} · {phone}. "
            f"Notificaciones Contratista: {consultant_city} · {consultant_email} · {consultant_phone}. En señal de aceptación, se firma en dos ejemplares de igual valor probatorio.",
        ),
    ]
