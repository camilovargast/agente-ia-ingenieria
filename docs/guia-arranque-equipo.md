# Guía de arranque del asistente de ingeniería

Proyecto 6 · Grupo 6-35-58 · Máster en Ciencia y Tecnología Informática, UC3M

Guarda el archivo `GRUPO_6-35-58.tgz` para levantar tu propia copia del asistente. Puedes usar el motor **Plantillas locales** sin cuenta ni token. **Copilot** es opcional y utiliza la cuenta de GitHub de quien configure la credencial.

## Preparar el equipo

- **macOS o Linux.** Abre una terminal con Bash o Zsh.
- **Windows.** Si aún necesitas Ubuntu en WSL, abre PowerShell como administrador y ejecuta `wsl --install -d Ubuntu`. Reinicia cuando Windows lo solicite, abre **Ubuntu** y completa la creación del usuario de Linux. Haz los pasos siguientes en esa terminal. [Instalación oficial de WSL](https://learn.microsoft.com/es-es/windows/wsl/install)

Si te falta `uv`, instálalo en la terminal de macOS, Linux o Ubuntu de WSL. Después abre una terminal nueva. `uv` prepara Python 3.11 y las dependencias del asistente durante el primer arranque, que requiere internet. [Instalación oficial de uv](https://docs.astral.sh/uv/getting-started/installation/)

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Comprueba que `uv --version` muestra una versión. Si Ubuntu indica que falta `curl`, ejecuta `sudo apt update` seguido de `sudo apt install -y curl ca-certificates` y repite la instalación.

## Descomprimir y arrancar

Pon el `.tgz` en la carpeta desde la que vas a trabajar. En macOS o Linux, entra en esa carpeta desde la terminal. Si descargaste el archivo en Windows, puedes copiarlo desde Ubuntu a tu carpeta de Linux. Sustituye `TU_USUARIO` por el nombre de usuario de Windows y ajusta `Downloads` si lo guardaste en otra carpeta.

```sh
mkdir -p "$HOME/proyecto6"
cp "/mnt/c/Users/TU_USUARIO/Downloads/GRUPO_6-35-58.tgz" "$HOME/proyecto6/"
cd "$HOME/proyecto6"
```

Desde la carpeta que contiene el archivo, descomprímelo y arranca la aplicación.

```sh
tar -xzf GRUPO_6-35-58.tgz
cd GRUPO_6-35-58
./arrancar
```

Abre [http://127.0.0.1:8000](http://127.0.0.1:8000) en el navegador de tu equipo. Deja abierta la terminal mientras uses la aplicación. Pulsa **Ctrl+C** para detenerla. Tus fuentes y artefactos quedan en `data/` dentro de tu copia.

## Probar el flujo en el navegador

1. Abre **Invernadero UC3M**. El **Resumen** de una copia nueva muestra **75 % de cadenas completas**.
2. Ve a **Validación → Ejecutar validaciones**. Aparece la regla R7 sobre el término «rápido» en `REQ-005`.
3. En **Artefactos**, abre y aprueba `ARQ-004` y `PRU-004`. Ve a **Trazabilidad** y comprueba que las cadenas completas suben al **100 %**.
4. Ve a **Exportación → Descargar ZIP**. Dentro encontrarás los Markdown, los modelos SysML v2, los escenarios Gherkin y la matriz CSV de los aprobados.

Para ensayar con datos nuevos en otra terminal, desde la raíz del proyecto ejecuta este comando y abre `http://127.0.0.1:8080`.

```sh
INGENIERIA_DATA="$(mktemp -d)" PORT=8080 ./arrancar
```

Para probar un caso propio, pulsa **Nuevo proyecto**, carga un PDF con texto, TXT, MD o DOCX en **Fuentes** y usa **Asistente → Analizar fuentes**. Elige la fuente y el motor **Plantillas locales**. Aprueba una necesidad en **Artefactos**, genera un requisito a partir de ella y apruébalo. Luego podrás usar ese requisito para generar arquitectura, diseño, verificación y validación.

## Activar Copilot de forma opcional

Cada persona que quiera usar IA generativa necesita acceso a GitHub Copilot en su propia cuenta. Las solicitudes se cargan a la cuota de esa cuenta. Empieza con el acta ficticia incluida en el proyecto, porque el motor envía al proveedor la parte del contexto seleccionada para generar las propuestas. [Autenticación del SDK de Copilot](https://docs.github.com/en/copilot/how-tos/copilot-sdk/auth/authenticate)

1. En GitHub, abre el formulario de **Fine-grained personal access tokens**. Selecciona tu cuenta personal en **Resource owner** y elige una fecha de expiración. [Crear token en GitHub](https://github.com/settings/personal-access-tokens/new)
2. En **Permissions → Account**, añade **Copilot Requests**. Genera el token y cópialo para usarlo en tu equipo. [Permiso Copilot Requests](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/authenticate-copilot-cli#authenticating-with-environment-variables)
3. Si la aplicación está abierta, detenla con **Ctrl+C**. Desde la carpeta donde está `arrancar`, ejecuta el bloque completo en Bash o Zsh. Pega el token cuando el bloque te lo pida. La entrada queda oculta.

```sh
{
  printf 'Pega el token de Copilot y pulsa Enter: '
  IFS= read -rs COPILOT_GITHUB_TOKEN
  printf '\n'
  export COPILOT_GITHUB_TOKEN
  ./arrancar
}
```

`COPILOT_GITHUB_TOKEN` es la variable de entorno que lee la aplicación al arrancar. Ese comando instala el SDK si hace falta y pasa el token al proceso local. Mantén privado su valor. Cuando el servidor esté listo, abre **Asistente**, elige una fase y selecciona **Copilot · IA generativa** en **Motor**. La primera llamada puede descargar el runtime oficial.

Para volver al modo de plantillas, detén el servidor y arranca de nuevo desde esa terminal.

```sh
unset COPILOT_GITHUB_TOKEN
./arrancar
```

## Resolver problemas habituales

| Situación | Qué hacer |
| --- | --- |
| `Se requiere uv` | Instala `uv`, abre una terminal nueva y vuelve a ejecutar `./arrancar`. |
| `No such file or directory` al lanzar `./arrancar` | Comprueba con `pwd` y `ls` que estás en la carpeta extraída `GRUPO_6-35-58` y que ahí aparece `arrancar`. |
| Puerto 8000 ocupado | Arranca con `PORT=8080 ./arrancar` y abre `http://127.0.0.1:8080`. |
| El instalador falla al descargar archivos | Comprueba la conexión e inténtalo de nuevo. La primera instalación descarga Python si hace falta, además de las dependencias. |
| El motor Copilot no aparece | Detén la aplicación y arranca con el bloque de token desde la misma terminal. Recarga la aplicación y busca **Copilot · IA generativa** en el selector **Motor**. |
| Copilot aparece pero falla al generar | Comprueba en GitHub el acceso de tu cuenta a Copilot y la vigencia del token con el permiso **Copilot Requests**. Puedes elegir **Plantillas locales** para seguir la demo. |
| El asistente pide entradas para generar | Carga una fuente con texto para analizarla. Para generar requisitos, aprueba primero una necesidad. Para los modelos y las pruebas, aprueba primero un requisito. |
| `Todas las propuestas ya existen en el proyecto` | Esas entradas ya generaron las mismas propuestas. Revísalas en **Artefactos**. Para volver a generarlas, rechaza antes las anteriores. |
| `Un actor no origina requisitos` | Enlaza el requisito con la necesidad o la restricción que involucra al actor. |

## Ejecutar las comprobaciones del repositorio

Para la revisión técnica del equipo, instala Node.js 22 o superior con npm y ejecuta `./pipeline` desde la carpeta del proyecto. El comando ejecuta las pruebas automáticas, valida OpenSpec, genera la documentación técnica y comprueba el arranque desde el paquete construido. Para mantener esa instalación en ejecución, usa `./pipeline --servir`.

El guion de la defensa está en `docs/defensa.md`. La presentación PechaKucha de 20 diapositivas está en `docs/presentacion-proyecto-6.pptx` y su guion, con las respuestas a las preguntas de la asignatura, en `docs/presentacion-pechakucha.md`. La [auditoría de la consigna](auditoria-proyecto-final.md) recoge las comprobaciones realizadas y las pendientes.
