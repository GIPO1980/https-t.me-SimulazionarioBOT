# Archivio storico — proposta M15/MEGA superata

La precedente proposta di costruire un archivio operativo M15 autonomo e una pipeline M15→MEGA è superata. Non deve essere usata per creare archivi paralleli o per avviare acquisizioni M15 sistematiche.

## Architettura dati corrente

- DEF1d su MEGA fornisce lo storico Daily e 1H.
- M1WEEK su MEGA è l'unico archivio operativo M1 ricorrente.
- Le nuove barre M1 non certificate restano nello staging e non alimentano gli scanner.
- Non creare copie storiche ridondanti, database paralleli o snapshot superflui.
- Il collegamento runtime Render → MEGA deve essere read-only.
- Le interrogazioni online sono temporanee e non scrivono automaticamente negli archivi.

Per il contratto attuale, gli stati verificati e la sequenza di lavoro consultare [ARCHITETTURA.TXT](../ARCHITETTURA.TXT). Per le regole grafiche consultare [SCANNER_REBUILD_M15_PLAN.md](SCANNER_REBUILD_M15_PLAN.md).
