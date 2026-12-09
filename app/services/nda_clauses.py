from typing import List, Tuple


def build_nda_clauses(platform_name: str = "HIDRION", post_term_years: int = 3) -> List[Tuple[str, str]]:
    """Cláusulas del Acuerdo Bilateral de Confidencialidad, Habeas Data y Propiedad Intelectual."""
    return [
        (
            "PRIMERA — OBJETO DEL ACUERDO",
            f"Regular la confidencialidad, custodia de la información, tratamiento de datos personales y protección de la propiedad intelectual "
            f"compartida o generada con ocasión de la implantación y operación bajo modalidad Software as a Service (SaaS) de la plataforma {platform_name}.",
        ),
        (
            "SEGUNDA — DEFINICIÓN DE INFORMACIÓN CONFIDENCIAL Y PROPIEDAD INTELECTUAL",
            "Se considera Información Confidencial: (1) De propiedad de EL CONTRATANTE: datos censales y personales de suscriptores bajo la Ley 1581 de 2012, "
            "lecturas, consumos, cartera y credenciales/tokens API de ALEGRA; y (2) De propiedad de EL CONTRATISTA: código fuente, scripts, arquitecturas, "
            "lógica de negocio de la PWA móvil y Dashboard, diseños de BD, flujos n8n y algoritmos, protegidos por la Decisión Andina 351 de 1993 (Art. 23), "
            "la Ley 23 de 1982 y la Ley 1273 de 2009.",
        ),
        (
            "TERCERA — MODELO SAAS Y TRANSMISIÓN DE DATOS (DECRETO 1074 DE 2015)",
            f"El software {platform_name} opera por suscripción SaaS y pertenece exclusivamente al CONTRATISTA sin venta ni cesión de código fuente. Todos los "
            f"datos operativos son propiedad exclusiva e inembargable de EL CONTRATANTE (Responsable del Tratamiento). EL CONTRATISTA actúa únicamente como "
            f"Encargado del Tratamiento conforme al Art. 2.2.2.25.5.2 del Decreto 1074 de 2015, obligándose a tratar los datos solo para las finalidades autorizadas, "
            f"salvaguardar su seguridad y guardar estricta confidencialidad.",
        ),
        (
            "CUARTA — OBLIGACIONES DE NO DIVULGACIÓN Y SEGURIDAD",
            "Ambas partes se obligan a mantener estricta reserva, utilizar la información exclusivamente para los fines del convenio, abstenerse de cederla o "
            "divulgarla a terceros sin autorización escrita y aplicar medidas técnicas razonables (cifrado en tránsito TLS/SSL, control de acceso y copias diarias).",
        ),
        (
            "QUINTA — PROCESAMIENTO CON IA (LLMs), MINIMIZACIÓN Y LÍMITES EXTERNOS",
            "EL CONTRATANTE autoriza el procesamiento de datos operativos mediante al menos un Modelo de Lenguaje (LLM) para automatización, soporte y análisis "
            "de comprobantes, aplicando EL CONTRATISTA criterios técnicos de minimización y seudonimización de datos personales sensibles conforme a la Ley 1581 de 2012 "
            "y el Decreto 1074 de 2015. Las políticas de almacenamiento de terceros proveedores externos de IA escapan al control del CONTRATISTA, quien obrará con debida diligencia técnica.",
        ),
        (
            "SEXTA — DEVOLUCIÓN AUTÓNOMA DE DATOS, DOMINIO WEB Y PURGA DE CREDENCIALES",
            "Durante la vigencia, EL CONTRATANTE dispondrá de exportación autónoma en formatos abiertos (.xlsx / .csv / .sql). Al finalizar el convenio por cualquier causa y sin sujeción a paz y salvo: (1) permanecerá habilitada la autodescarga de datos durante treinta (30) días calendario previos a la purga definitiva del servidor (Art. 2.2.2.25.5.2 Decreto 1074/2015); (2) EL CONTRATANTE conserva propiedad y control directo de su dominio web institucional y hosting; y (3) vencido dicho término o confirmada la descarga, EL CONTRATISTA revocará credenciales de ALEGRA y eliminará copias remanentes.",
        ),
        (
            "SÉPTIMA — VIGENCIA Y RESERVA POST-CONTRACTUAL",
            f"Las obligaciones de confidencialidad rigen desde la suscripción del presente acuerdo y permanecerán vigentes durante toda la ejecución del convenio y por un "
            f"término adicional de {int(post_term_years)} años contados a partir de su terminación.",
        ),
        (
            "OCTAVA — RÉGIMEN SANCIONATORIO Y SOLUCIÓN DE CONTROVERSIAS",
            "El incumplimiento comprobado faculta a la parte afectada para ejercer acciones civiles y penales conforme a la Ley 1273 de 2009 y la Ley 1581 de 2012, "
            "agotando previamente arreglo directo y conciliación extrajudicial bajo la Ley 2220 de 2022.",
        ),
    ]
