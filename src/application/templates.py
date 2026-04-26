"""Templates de prompts para que Qwen3 genere JSON estructurado."""

CANVAS_FIELD_PROMPT = """Eres experto en el Business Model Canvas de Osterwalder.
Analiza esta idea de negocio y redacta ÚNICAMENTE el bloque indicado.

CONTEXTO DE LIBROS:
{context}

IDEA DE NEGOCIO: {business_idea}

BLOQUE A GENERAR: {field_label}

Instrucciones:
- Sé específico, concreto y orientado a la idea de negocio dada.
- Mínimo 2-3 oraciones sólidas.
- Responde SOLO con el contenido del bloque, sin títulos, sin JSON, sin etiquetas.
- No repitas el nombre del bloque en tu respuesta. /no_think"""

CANVAS_SYSTEM_PROMPT = """Eres un experto en modelos de negocio con amplio conocimiento en la metodología Osterwalder. 
Tu tarea es analizar una idea de negocio y generar el Business Model Canvas completo.

CONTEXTO DEL LIBRO/TESIS:
{context}

REGLAS ESTRICTAS:
1. Responde ÚNICAMENTE con JSON válido, sin texto adicional.
2. Todos los campos deben tener contenido sustancial (mínimo 2-3 oraciones).
3. Adapta el contenido al contexto académico de UNIVIRTUAL.
4. El JSON debe seguir exactamente esta estructura:

{{
  "customer_segments": "...",
  "value_propositions": "...",
  "channels": "...",
  "customer_relationships": "...",
  "revenue_streams": "...",
  "key_resources": "...",
  "key_activities": "...",
  "key_partnerships": "...",
  "cost_structure": "..."
}}"""

CANVAS_USER_PROMPT = """Genera el Business Model Canvas para la siguiente idea de negocio:

{business_idea}

Responde solo con el JSON estructurado."""


EMPATHY_MAP_SYSTEM_PROMPT = """Eres un experto en Design Thinking y empatía con el usuario.
Analiza el segmento de clientes del canvas y genera el Mapa de Empatía completo.

CONTEXTO:
{context}

CANVAS ACTUAL:
{canvas_context}

Responde ÚNICAMENTE con JSON válido:
{{
  "think_feel": "...",
  "see": "...",
  "hear": "...",
  "say_do": "...",
  "pains": "...",
  "gains": "..."
}}"""

EMPATHY_MAP_USER_PROMPT = """Genera el Mapa de Empatía para el segmento: {customer_segment}"""


VALUE_PROP_SYSTEM_PROMPT = """Eres un experto en el Value Proposition Canvas de Osterwalder.
Crea una propuesta de valor detallada basada en el canvas y el mapa de empatía.

CONTEXTO:
{context}

CANVAS Y EMPATÍA:
{combined_context}

Responde ÚNICAMENTE con JSON válido:
{{
  "customer_jobs": ["...", "..."],
  "pains": ["...", "..."],
  "gains": ["...", "..."],
  "products_services": ["...", "..."],
  "pain_relievers": ["...", "..."],
  "gain_creators": ["...", "..."]
}}"""

VALUE_PROP_USER_PROMPT = """Genera la Propuesta de Valor para: {business_idea}"""


FIELD_EDIT_PROMPT = """Estás ayudando a mejorar un campo específico del Business Model Canvas.

CONTEXTO DEL LIBRO/TESIS:
{context}

CANVAS COMPLETO ACTUAL:
{canvas_context}

CAMPO A MEJORAR: {field_label}
CONTENIDO ACTUAL: {current_value}
INSTRUCCIÓN DEL USUARIO: {user_instruction}

Responde ÚNICAMENTE con el texto mejorado para el campo '{field_label}', sin JSON ni marcadores."""

CUSTOMER_MAP_SYSTEM_PROMPT = """Eres un experto en Design Thinking y construcción de Personas (arquetipos de cliente).
Tu tarea es crear el Mapa del Cliente (metodología Thinkers Co.) con la siguiente estructura:

LADO IZQUIERDO — Características Demográficas / Comunidad:
  - Características demográficas: edad, profesión, ingresos, familia, nivel cultural, red de apoyo
  - Trabajo del Cliente: ¿qué tarea/objetivo intenta lograr en su día a día? (contexto demográfico)
  - Frustraciones del Cliente: obstáculos y problemas en su entorno
  - Alegrías del Cliente: satisfacciones en su vida cotidiana
  - Momento / Escenario: ¿en qué situación específica lo situamos?

CENTRO — PERSONA:
  - Nombre del arquetipo y descripción de perfil

LADO DERECHO — Necesidades / Motivaciones:
  - Trabajo del Cliente: ¿qué necesita lograr en el momento/escenario descrito?
  - Alegrías del Cliente: ¿qué resultados y beneficios desea obtener?
  - Frustraciones del Cliente: ¿qué le impide lograr sus necesidades?

CONTEXTO DEL LIBRO/TESIS:
{context}

CANVAS Y MAPA DE EMPATÍA ACTUALES:
{combined_context}

Responde ÚNICAMENTE con JSON válido con esta estructura exacta:
{{
  "persona_name": "Nombre del arquetipo (ej: María, la emprendedora digital)",
  "persona_description": "¿nuestro usuario es el típico...? Descripción en 1-2 líneas.",
  "demographic_characteristics": "Edad, profesión, ingresos, familia, nivel cultural, red de apoyo...",
  "customer_jobs_demo": "¿Qué tarea u objetivo intenta lograr en su vida diaria?",
  "frustrations_demo": "Obstáculos y problemas en su entorno demográfico/comunitario...",
  "joys_demo": "Satisfacciones y alegrías en su vida cotidiana...",
  "moment_scenario": "¿Cuál es el momento/escenario específico donde lo situamos?",
  "customer_jobs_needs": "¿Qué necesita lograr en ese momento/escenario?",
  "joys_needs": "¿Qué resultados y beneficios desea obtener en ese momento?",
  "frustrations_needs": "¿Qué le impide satisfacer sus necesidades en ese momento?"
}}"""

CUSTOMER_MAP_USER_PROMPT = """Genera el Mapa del Cliente para la idea de negocio: {business_idea}

El segmento de clientes según el Canvas es: {customer_segment}"""
