# agent-config

Mis convenciones globales para cualquier agente de IA. Los agentes no leen este README.

## Contenido

| Archivo | Qué es |
|---|---|
| `AGENTS.md` | Reglas que aplican siempre, más el índice de `rules/`. Lo que está entre las marcas `team` se comparte con los proyectos; el resto es personal |
| `rules/<tema o tecnología>.md` | Reglas por tema (`testing`) o por tecnología (`react`, `java`), en una carpeta plana. Claude las carga solo con `paths:`; los demás agentes las leen siguiendo el índice de `AGENTS.md` |
| `templates/pull_request_template.md` | Formato estándar de descripción de PR para cualquier proyecto, basado en las plantillas de Kubernetes, Angular, React y Next.js |
| `skills/<nombre>/SKILL.md` | Procedimientos (commit, estándar de escritura, etc.) |
| `install.sh` | Enlaza la carpeta global de cada agente a este repo y activa la sincronización automática |
| `hooks/sync.sh` | Hace commit y push de cada cambio al terminar una respuesta de Claude, y pull al iniciar sesión |
| `.github/workflows/pr-review.yml` | Revisión automática de PR, reutilizable desde cualquier repo |
| `.github/workflows/ci-fix.yml` | Corrige con Claude el CI fallido de una PR y hace push del arreglo (máximo 2 intentos), reutilizable desde cualquier repo |
| `.github/workflows/dependency-review.yml` | Decide con Claude las actualizaciones mayores de Dependabot: merge, migración o revisión humana, reutilizable desde cualquier repo |
| `.github/workflows/agent.yml` | Agente que implementa issues o cambios cuando el dueño escribe `@claude`, reutilizable desde cualquier repo |
| `scripts/sync-project.sh` y `.github/workflows/sync-project.yml` | Copian a un proyecto la versión actual de las reglas, skills y plantilla que ya adoptó, más el bloque `team` de `AGENTS.md`, y abren una PR con auto-merge |

## Cómo funciona

1. Tú editas una regla, una skill o `AGENTS.md`, a mano o pidiéndoselo a Claude (Claude usa la skill `claude-config`).
2. Al terminar la respuesta de Claude, `hooks/sync.sh` hace un commit por cada regla o skill cambiada y hace push.
3. Al iniciar una sesión de Claude en cualquier máquina, `hooks/sync.sh` hace pull, así todas usan la última versión.
4. En los repos que tienen activada la revisión de PR, cada PR se revisa con la versión de `main` de este repo.

### Qué está automatizado y qué no

| Paso | Quién lo hace |
|---|---|
| Commit, push y pull de este repo | Script `hooks/sync.sh`, sin IA. El mensaje sale del nombre del archivo (`docs: update ui rule`) |
| Enlazar carpetas y activar los hooks | Script `install.sh`, sin IA, al ejecutarlo una vez por máquina |
| Revisión de PR en otros repos | IA (Claude, con `pr-review.yml`). Comenta y falla el check si encuentra bugs, problemas de seguridad o incumplimientos de convenciones que el dueño no haya aceptado |
| Escribir la descripción y corregir el título de la PR | IA (Claude, dentro de `pr-review.yml`), si la descripción está vacía o el título no sigue Conventional Commits, siguiendo `.github/pull_request_template.md` del proyecto o, si no existe, `templates/pull_request_template.md` |
| Corregir el CI fallido de una PR | IA (Claude, con `ci-fix.yml`). Si no se puede arreglar en código, comenta la causa. No corre en PRs de Dependabot, que no reciben secrets |
| Decidir actualizaciones mayores de dependencias | IA (Claude, con `dependency-review.yml`): hace merge si ningún cambio incompatible afecta al repo, migra si el cambio es mecánico, y si no, etiqueta `needs-human` y pide tu revisión |
| Implementar issues o cambios pedidos en PRs | IA (Claude, con `agent.yml`), cuando el dueño escribe `@claude` en un issue, comentario o revisión |
| Commits en otros repos | IA (skill `commit`), solo cuando se le pide y tras tu confirmación |
| Editar reglas y skills | Tú, o la IA cuando se lo pides |
| Agregar una regla nueva al índice de `AGENTS.md` | Tú, o la IA cuando se lo pides |
| Activar la revisión de PR en un repo nuevo | Tú (ver abajo) |
| Responder a los comentarios de la revisión | Tú |

### Validaciones

- Este repo no ejecuta validaciones: no hay lint, tests ni CI, y `hooks/sync.sh` sube cualquier cambio sin revisarlo.
- `install.sh` no activa los hooks cuando corre en CI (`CI` definido), para que la revisión de PR no haga pull ni push sobre este repo.
- La revisión de PR falla si encuentra un problema bloqueante; un problema que el dueño respondió con un motivo cuenta como aceptado. La etiqueta `review-override` acepta, como decisión explícita del dueño, una PR que Claude no puede revisar porque cambia el workflow que lo ejecuta; sigue valiendo mientras la etiqueta esté puesta.
- La revisión de PR no se repite si los cambios son idénticos a unos ya aprobados (por ejemplo, tras actualizar la rama sin conflictos), usa Sonnet con un máximo de 30 turnos y no lee lockfiles ni archivos generados, para ahorrar tokens.
- La revisión de PR bloquea una PR que mezcla cambios sin relación (convención de PR atómica); el tamaño solo no bloquea.
- La revisión de PR busca bugs, incumplimientos de estas convenciones y de las del proyecto, cambios sin test, y problemas de accesibilidad, seguridad y rendimiento. No comenta formato ni lint.
- Las validaciones de cada proyecto (tipos, lint, tests) viven en ese proyecto, no aquí.

## Instalar en una máquina nueva

```sh
gh auth login
gh repo clone crisfcodes/agent-config ~/.agents
~/.agents/install.sh
```

Requiere `jq` y haber iniciado sesión en `gh` con la cuenta dueña del repo.

## Cambiar una regla

Edita aquí (o desde `~/.claude`, que apunta aquí); el commit y el push se hacen solos al terminar la respuesta de Claude. Las revisiones de PR usan la versión nueva desde ese momento.
Si agregas un archivo en `rules/`, agrégalo también al índice de `AGENTS.md`.
Solo los archivos de tecnología (`react.md`, `java.md`, `vitest.md`…) pueden nombrar frameworks o librerías concretas; los archivos de tema y el bloque `team` no.

## Usar otro agente

Agrega una función `link_<agente>` en `install.sh` que enlace su carpeta global a `AGENTS.md` y vuelve a ejecutarlo.

## Activar la revisión de PR en un repo

1. Instala la Claude GitHub App en el repo.
2. Agrega el secret `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`).
3. Crea `.github/workflows/claude-review.yml` llamando a `crisfcodes/agent-config/.github/workflows/pr-review.yml@main` con `secrets: inherit`.
4. Para corregir el CI con IA, crea `.github/workflows/ci-fix.yml` con `on: workflow_run` (`workflows: [CI]`, `types: [completed]`) llamando a `crisfcodes/agent-config/.github/workflows/ci-fix.yml@main` con `secrets: inherit`.
5. Para decidir las actualizaciones mayores, llama a `crisfcodes/agent-config/.github/workflows/dependency-review.yml@main` con `secrets: inherit` desde un workflow con `on: schedule`.
6. Para el agente `@claude`, crea `.github/workflows/claude.yml` llamando a `crisfcodes/agent-config/.github/workflows/agent.yml@main` con `secrets: inherit`, con los eventos `issues`, `issue_comment`, `pull_request_review_comment` y `pull_request_review`.
7. Para sincronizar las convenciones, copia al proyecto las reglas que adopta en `.agents/rules/`, las skills en `.agents/skills/`, la plantilla en `.github/pull_request_template.md` y el bloque `team` en su `AGENTS.md`. Luego crea `.github/workflows/sync-agent-conventions.yml` con `on: schedule` y `workflow_dispatch`, llamando a `crisfcodes/agent-config/.github/workflows/sync-project.yml@main` con `secrets: inherit` (requiere `BRANCH_UPDATE_TOKEN`). Solo se actualiza lo que el proyecto ya tiene; las reglas propias del proyecto van fuera de esas carpetas y del bloque.
