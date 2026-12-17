# Manual: proveedores de IA del asistente

Cómo añadir un proveedor de IA y elegir el modelo **principal** y el de **respaldo** del Asistente ERP, sin
modificar el código. Corresponde al Sprint 10 (módulo `chatbot_assistant` 18.0.1.15.1 o superior).

Versión para imprimir: [MANUAL_PROVEEDORES_IA.pdf](MANUAL_PROVEEDORES_IA.pdf).

Las capturas son del prototipo en Odoo 18, con la base de datos sintética de la tesis y las APIs reales de Groq y
Google Gemini (17/12/2026). Las API keys se ven ocultas (puntos); las de las capturas son de ejemplo.

---

## 1. Antes de empezar

- Inicie sesión con un usuario **administrador** (grupo Ajustes de Odoo o «Administrador chatbot»).
  Los demás usuarios no ven el menú ni las API keys.
- Tenga a mano la **API key** del proveedor. Se obtiene en la web de cada uno; por ejemplo, Google AI Studio
  para Gemini o console.groq.com para Groq. Las claves de Groq empiezan por `gsk_` y las de Gemini por `AIza`.
- Si viene de una versión anterior, actualice el módulo (sección 8). Las claves que ya estaban guardadas en
  Ajustes pasan solas a su proveedor.

**Conceptos**

| Término | Qué es |
|---|---|
| Proveedor de IA | La empresa que ejecuta el modelo (Google, Groq, OpenAI…). Cada proveedor guarda su URL y su API key. |
| Modelo | El modelo de lenguaje concreto de un proveedor, por ejemplo `openai/gpt-oss-120b` en Groq. |
| Modelo principal | El que interpreta todas las preguntas del chat. |
| Modelo de respaldo | El que responde cuando el principal no está disponible (cuota agotada, servicio caído, sin red, clave inválida). Conviene que sea de **otro proveedor**. |
| Modo JSON | Cómo se le pide al modelo que responda en JSON. Lo completa la plantilla de cada proveedor. |

---

## 2. Menús del chatbot y Proveedores de IA

La aplicación **Chatbot** agrupa sus opciones en tres menús, como las aplicaciones estándar de Odoo:

| Menú | Opciones |
|---|---|
| Consultas | Sesiones · Auditoría |
| Reportes | Métricas |
| Configuración | Ajustes · Inteligencia artificial (Proveedores de IA, Modelos de IA) · Seguridad (Permisos por consulta) |

![Menú Configuración del chatbot](manual_proveedores/00c_menu_configuracion.png)

Abra **Chatbot → Configuración → Proveedores de IA**. Al instalar el módulo ya existen **Google Gemini** y
**Groq**. Las filas en amarillo son proveedores que todavía no tienen API key.

![Lista de proveedores sin API key](manual_proveedores/01_lista_proveedores.png)

Columnas: tipo de API (la propia de Gemini o la compatible con OpenAI), modo JSON, URL, si tiene API key, cuántos
modelos hay en su catálogo y si está elegido en Ajustes como principal o respaldo.

---

## 3. Configurar un proveedor

### 3.1 Pegar la API key y guardar

Abra el proveedor (en el ejemplo, **Groq**), pegue la clave en **API Key** y pulse **Guardar** (ícono de la nube).
Si la clave parece de otro proveedor (por ejemplo, una clave de Gemini en Groq), Odoo avisa y no la guarda.

![Formulario de Groq con la API key](manual_proveedores/02_groq_api_key.png)

### 3.2 Actualizar modelos

Pulse **Actualizar modelos**. El módulo consulta al proveedor qué modelos de texto ofrece y los guarda en el
catálogo. No borra ninguno: los que el proveedor retira quedan marcados como «no disponibles».

![Catálogo de Groq actualizado: 4 modelos de texto](manual_proveedores/03_groq_actualizar_modelos.png)

### 3.3 Probar conexión

Pulse **Probar conexión**. Comprueba que la API key funciona y que el modelo responde **en JSON**, y muestra el
tiempo de respuesta.

![Prueba de conexión exitosa con Groq](manual_proveedores/04_groq_probar_conexion.png)

Repita los mismos pasos con **Google Gemini** (u otro proveedor) para tener dos proveedores listos: uno para el
modelo principal y otro para el respaldo.

---

## 4. Añadir un proveedor nuevo

En **Proveedores de IA** pulse **Nuevo** y elija la **Plantilla**. La plantilla completa el nombre, el código, el
tipo de API, la URL, el modo JSON y los enlaces a la documentación. Solo falta pegar la API key, guardar y repetir
los pasos 3.2 y 3.3.

![Nuevo proveedor con la plantilla OpenAI](manual_proveedores/05_nuevo_proveedor_openai.png)

**Plantillas disponibles** (datos tomados de la documentación oficial de cada proveedor, diciembre de 2026):

| Plantilla | URL de la API | Modo JSON | Observación |
|---|---|---|---|
| Google Gemini | API propia de Gemini | Esquema de Gemini | Proveedor evaluado en la tesis |
| Groq | `https://api.groq.com/openai/v1` | Modo JSON | Proveedor evaluado en la tesis |
| OpenAI | `https://api.openai.com/v1` | Esquema JSON estricto | |
| Mistral AI | `https://api.mistral.ai/v1` | Esquema JSON estricto | |
| DeepSeek | `https://api.deepseek.com` | Modo JSON | Su documentación solo describe el modo JSON |
| OpenRouter | `https://openrouter.ai/api/v1` | Solo instrucción en el prompt | El esquema depende de cada modelo; así funciona con todos |
| Ollama (local) | `http://localhost:11434/v1` | Modo JSON | Modelos en el propio servidor; no pide API key |
| Otro compatible con OpenAI | La que indique el proveedor | Modo JSON | Para cualquier otro servicio con la API de OpenAI |

Notas:

- **Ollama en Docker:** si Odoo corre en Docker y Ollama en el mismo equipo, use
  `http://host.docker.internal:11434/v1`. Si Ollama es otro servicio del mismo `docker-compose`, use el nombre del
  servicio, por ejemplo `http://ollama:11434/v1`.
- **Seguridad:** la URL debe empezar por `https://`. Solo se admite `http://` para modelos locales (localhost o un
  servicio de la misma red), porque la API key viajaría sin cifrar.
- **Modo JSON:** si un modelo falla la prueba de conexión por no devolver JSON, cambie el modo a «Modo JSON» o
  «Solo instrucción en el prompt». En cualquier modo, el validador del asistente revisa la respuesta: un modelo que
  responde mal pide aclaración, pero nunca entrega datos inventados.
- Se pueden registrar **varias cuentas** del mismo proveedor (por ejemplo, dos de OpenAI); cada una recibe un
  código distinto (`openai`, `openai_2`).

---

## 5. Elegir el modelo principal y el de respaldo

Menú **Chatbot → Configuración → Ajustes**.

### 5.1 Modelo principal

1. En **Proveedor**, elija uno de los proveedores configurados. Debajo se ve el estado de su API key y el enlace
   **Proveedores de IA**.
2. En **Modelo**, elija el modelo. Al cambiar de proveedor se propone su modelo recomendado, o el primero de su
   catálogo.

![Ajustes: Groq como proveedor principal con openai/gpt-oss-120b](manual_proveedores/06_ajustes_principal.png)

### 5.2 Modelo de respaldo

1. Marque **Usar modelo de respaldo**.
2. Elija el **Proveedor** y el **Modelo** del respaldo. Se recomienda otro proveedor, para que una caída del
   principal no afecte también al respaldo.

![Ajustes: Google Gemini como respaldo con gemini-3.1-flash-lite](manual_proveedores/07_ajustes_respaldo.png)

### 5.3 Guardar

Pulse **Guardar**. Odoo prueba la conexión de los modelos que cambiaron y la registra en **Estado del proveedor**
y **Estado del respaldo**:

- Si la API key es inválida o el modelo no existe, **no se guarda** y se muestra el motivo.
- Si un modelo no responde por un fallo pasajero, se guarda igual siempre que el otro responda, y queda anotado
  como «No se pudo verificar».
- No se puede elegir el mismo modelo como principal y como respaldo.

![Ajustes guardados con la conexión verificada](manual_proveedores/08_ajustes_guardados.png)

---

## 6. Comprobar que funciona

En **Proveedores de IA**, la columna **Uso en Ajustes** indica qué proveedor es el principal y cuál el respaldo.

![Proveedores con su uso en Ajustes](manual_proveedores/09_lista_con_uso.png)

Pregunte en el chat del **Asistente ERP** (Discuss). Los datos siempre salen de Odoo; la IA solo interpreta la
pregunta.

![Consultas respondidas con Groq como modelo principal](manual_proveedores/10_chat.png)

En **Chatbot → Consultas → Auditoría**, cada consulta muestra el **Proveedor** y el **Modelo** que respondió, y si respondió el
respaldo.

![Auditoría de una consulta: proveedor groq y modelo openai/gpt-oss-120b](manual_proveedores/11_auditoria_consulta.png)

---

## 7. Protecciones y mensajes frecuentes

Un proveedor elegido en Ajustes **no se puede archivar ni eliminar**. Primero hay que elegir otro en Ajustes.

![Aviso al intentar archivar un proveedor en uso](manual_proveedores/12_proveedor_en_uso.png)

| Mensaje | Qué hacer |
|---|---|
| «Falta la API Key de … Agréguela en Chatbot → Configuración → Proveedores de IA.» | Abra el proveedor y pegue su clave. |
| «Esa API Key parece de Google Gemini…» (o de Groq) | La clave es de otro proveedor; pegue la correcta. |
| «La URL de … debe usar https» | Use la URL `https://` del proveedor (http solo para modelos locales). |
| «API Key inválida o sin permiso (401/403)» | Revise o regenere la clave en la web del proveedor. |
| «Modelo no encontrado o no disponible (404)» | Pulse «Actualizar modelos» y elija otro modelo. |
| «Cuota/límite alcanzado (HTTP 429)» | Espere, cambie de modelo o configure un respaldo de otro proveedor. |
| «El proveedor rechazó la petición (HTTP 400)…» | El modelo no admite el modo JSON elegido: cambie el modo JSON del proveedor. |
| «El código de un proveedor no se puede cambiar» | Cree el proveedor de nuevo con otro nombre. |

**Recomendación:** antes de usar en producción un modelo que no fue evaluado en la tesis, evalúelo con el conjunto
de 106 consultas (`scripts/chatbot_eval_runner.py`). Los resultados del Capítulo 5 corresponden a los cinco modelos
evaluados.

---

## 8. Probar en el ambiente local

1. Descargue los cambios: `git checkout main` y `git pull`.
2. Actualice el módulo: `.\scripts\update-module.ps1 -ModuleName chatbot_assistant`.
   La actualización a 18.0.1.15.0 crea los proveedores Gemini y Groq y mueve a cada uno la API key que tenía
   guardada en Ajustes. Si una clave no tiene el formato esperado, se deja donde estaba y se registra un aviso en el
   log; en ese caso, péguela en **Proveedores de IA**.
3. Recargue el navegador (Ctrl+F5) y siga este manual desde la sección 2.
