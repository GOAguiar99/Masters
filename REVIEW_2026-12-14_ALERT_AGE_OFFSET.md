# Revisão 2026-12-14: offset do gerador na idade do alerta

Justificativa das mudanças deste PR, para revisão antes da defesa.

## 1. O problema

Nos resultados, o perfil `high` tem atraso Voice **menor** que `low`/`medium`, apesar de ter mais carga:

| Cenário | high | medium/low |
|---|---|---|
| Uniforme, 100 veículos, P95 VO | ≈ 2,2 ms | 4,6–4,9 ms |
| Hotspot, P95 VO (DCF/EDCA/emergency) | 18,5 / 20,0 / 14,6 ms | 28,9–31,5 ms |

Lido diretamente, isso sugere que "mandar mais pacotes reduz o atraso", o que não faz sentido e parece erro de aplicação.

## 2. A causa: a métrica inclui o gerador do alerta

Os perfis não mudam só a carga BE: mudam também o gerador do alerta (`presentation/index.html`, slide 17; `chapters/4-chapter.tex:554-562`).

| Perfil | BE (média) | Alerta: período · cópias · Δ (intervalo) · J (jitter) |
|---|---|---|
| low | 500 ms | 120 ms · 3 · 20 ms · 5 ms |
| medium | 250 ms | 75 ms · 4 · 15 ms · 5 ms |
| high | 125 ms | 20 ms · 8 · 5 ms · 2 ms |

No código (`veins-inet-qos/veins_qos/src/traffic/CrashBurstApp.cc:143-165`):

- o alerta lógico nasce em t₀ e **todas** as cópias carregam t₀ no `CreationTimeTag`;
- a cópia *i* só é enviada em t₀ + max(0, i·Δ + U(−J, J)): o jitter vale **também para a cópia 0**;
- o receptor (`CritPacketSender.cc:177`) grava `agora − t₀` para a primeira cópia aceita.

Logo, idade do alerta = deslocamento do gerador + atraso de rede. Dois efeitos dependem do perfil e não da MAC:

1. **Jitter da cópia 0**: P95 de max(0, U(−J, J)) = 0,9·J → ≈ 1,8 ms (high) e ≈ 4,5 ms (medium/low). Explica quase todo o piso uniforme (2,2 contra 4,6–4,9 ms). Já documentado em `chapters/5-chapter.tex:395-406`.
2. **Espera pela repetição**: se a cópia 0 colide, o receptor espera a próxima, Δ depois: 5 ms no high, 15–20 ms em medium/low. No hotspot, ≈ 1 em 5 cópias VO colide em qualquer perfil, então o P95 de medium/low passa de 25 ms.

Conclusão: o atraso menor do high é **por construção do gerador**, não por efeito da carga. As comparações válidas são **entre políticas dentro de um perfil**. As conclusões da dissertação usam só esse tipo de comparação e não mudam.

### Quanto o offset pesa no hotspot medium/low

O deslocamento da cópia 0 é no máximo J = 5 ms. Se ele fosse descontado de cada amostra, cada amostra cairia no máximo 5 ms, e o P95 também. O P95 sem offset ficaria entre ~24 e ~31 ms. O que domina é Δ (15–20 ms), não J.

### Por que contar desde t₀ é defensável

A referência de 25 ms (3GPP TS 22.186) é um orçamento do evento até a recepção. Para comparar com ela, a origem t₀ é a correta: um sistema real com esse jitter e esse Δ também teria esse atraso. O problema é **atribuir** o número à MAC, não o número em si.

## 3. Mudanças neste PR

### Apresentação (`presentation/index.html`)

| Slide | Mudança | Motivo |
|---|---|---|
| 17 (Tráfego) | Destaque: cada perfil muda juntos o BE e o gerador; J e Δ entram na idade do alerta; o high tem atraso menor **por construção**; comparar políticas dentro do perfil. Nota do apresentador estendida; tempo do slide de 65 para 75 s. | Primeiro lugar onde os perfis aparecem; evita a leitura "mais carga, menos atraso". |
| 29 (Hotspot por perfil) | Card "Por que o P95 passa de 25 ms" virou "Por que o high tem atraso menor que o low", citando Δ e J e terminando com "Compare as colunas, não as linhas". Nota ajustada. | A tabela mostra os três perfis lado a lado e convida à comparação entre linhas. |
| 17 (Tráfego), revisão 2 | A frase final do destaque diz agora que, na idade do alerta, as políticas se comparam dentro do perfil e que, para comparar perfis, se usa o **atraso por cópia** (Backup O). Nota ajustada. | Ver §5. |
| 29 (Hotspot por perfil), revisão 2 | O card "Por que o high tem atraso menor que o low" virou **"Só o canal: atraso por cópia (P95, ms)"**, com uma mini-tabela DCF/EDCA/emerg. × perfil e a tag Backup O. Nota estendida. | Mostra o número que isola o canal, em vez de só explicar a inversão. |
| 30 ("Para ler") | No card "O piso de 2,2 ms é o gerador": "por cópia, o piso é o tempo no ar (≈ 0,2–0,3 ms)"; tag Backups J, O. | |
| Backup O (novo) | Tabela completa: uniforme e hotspot × 3 perfis × 5 políticas, P95 da idade do alerta, por cópia e do acesso MAC, mais o método. | Referência para perguntas da banca. |
| Backup P (novo) | Gráfico de barras empilhadas: idade média do alerta = **canal** (atraso por cópia) + **gerador** (envio da cópia recebida − t₀), por carga × perfil × DCF/EDCA/emergency. SVG inline com tooltip por barra; gerado por `scripts/plot_vo_age_decomposition.py` → `presentation/assets/fig_vo_age_decomposition.svg`. Os slides 29 e Backup O apontam para ele. | As médias somam exatamente, então o gráfico mostra de onde vem cada ms: no hotspot medium/low ≈ 85 % é gerador; no high a emergency reduz canal (1,65 → 0,35 ms) e gerador (2,89 → 2,44 ms). |
| 33 (Implicações) | Removido o marcador "hotspot medium/low 29–31 (todas)" e a frase correspondente no rodapé e nas notas. O rodapé diz agora que os valores contam desde o evento, que o piso uniforme é o deslocamento do gerador e (revisão 2) quanto o canal responde medido por cópia: ≈ 0,2–0,6 ms no uniforme, ≈ 3 ms no hotspot, 0,8 ms na emergency high. O slide passou de 7 para 6 passos. | Num slide de recomendações, o número aparecia sem contexto e parecia erro de aplicação. O dado e a explicação continuam no slide 29. |

### Dissertação (edições locais que já existiam antes desta revisão)

- `−30%` → `−29%` nas perdas Voice por colisão, emergency contra EDCA, em `beforetext/beforetext.tex` (Resumo e Abstract), `chapters/0-Intro.tex`, `chapters/5-chapter.tex` e `chapters/6-chapter.tex`. Conferido: 17,8/25,2 = 0,706 → −29,4%. No cap. 5 o conflito com o upstream foi resolvido mantendo também a nova referência à figura de densidade (`fig:eval:vo_density`).
- `Figs/fig_07_v2x_control_actions_by_load_highway_heavy.{pdf,svg}`: figura regenerada encontrada sem commit; a origem da mudança não foi verificada nesta revisão. **Revisar antes de aprovar.**

## 4. Pendências (não feitas neste PR)

- A apresentação ainda diz **−30%** (título do slide 27, slide "Para ler" e notas), enquanto o texto agora diz −29%.
- O slide 33 ainda mostra "uniforme medium/low 4,6–4,9" ao lado de "uniforme high 2,2". A inversão aparente agora é explicada no rodapé, que também traz os valores por cópia.
- O texto do mestrado ainda não tem o atraso por cópia: ver §6.

## 5. Recalcular com os traces existentes: atraso por cópia

A primeira versão desta seção dizia que o offset só poderia ser removido rodando a simulação de novo. **Isso estava errado.** Os `.vec` já guardam o que é preciso, e o atraso de cada cópia sai exato, sem simulação nova (`scripts/extract_vo_per_copy_delay.py`).

**Vetores usados** (todos já gravados nas rodadas de `veins_inet_highway_{heavy,light}/results`):

| Vetor | O que dá |
|---|---|
| `node[s].app[1]` `packetSent:vector(packetBytes)` (`CrashBurstApp`) | instante em que a app entrega cada cópia |
| `node[s].wlan[0].mac.{hcf,dcf}` `packetSentToPeer:vector(packetBytes)` | fim da transmissão de cada frame; o frame de alerta tem tamanho próprio (238/240 B no medium, diferente do BE) |
| `node[r].app[0]` `voEndToEndDelay:vector` | `t_recv` (tempo do registro) e a idade `t_recv − t₀` (valor) |

**Pareamento:**
1. Broadcast sem retry e FIFO ⇒ a n-ésima cópia da app é o n-ésimo frame de alerta na MAC. Contagens iguais nas 120 rodadas (por exemplo, 1600 ↔ 1600 no hotspot medium), e nenhuma transmissão antes do envio.
2. Toda recepção aceita cai ≤ 1 µs depois do fim de uma transmissão de alerta ⇒ a cópia recebida fica identificada sem ambiguidade, inclusive no high, onde as janelas de cópias de alertas consecutivos se sobrepõem.
3. Uma rodada tem um único veículo acidentado (node 0).

**Métricas:**
- **idade do alerta** = `t_recv − t₀` (a da dissertação, inalterada);
- **atraso por cópia** = `t_recv − envio_app(cópia recebida)` = fila + contenção + tempo no ar. Sem J e sem Δ;
- **acesso MAC** = `tx_mac − envio_app`, para **todas** as cópias, entregues ou não (sem viés de sobrevivência).

**Resultado** (P95 em ms, 100 veículos, 3 sementes juntas; CSV completo em `scripts/out/vo_per_copy_summary.csv`):

| Carga · perfil | Idade DCF / EDCA / emerg. | Por cópia DCF / EDCA / emerg. | Acesso MAC DCF / EDCA / emerg. |
|---|---|---|---|
| uniforme · low | 4,62 / 4,62 / 4,69 | 0,185 / 0,185 / 0,185 | 0,184 / 0,184 / 0,184 |
| uniforme · medium | 4,81 / 4,73 / 4,89 | 0,209 / 0,209 / 0,209 | 0,208 / 0,208 / 0,208 |
| uniforme · high | 2,24 / 2,24 / 2,21 | 0,559 / 0,499 / 0,404 | 0,562 / 0,479 / 0,393 |
| hotspot · low | 25,2 / 25,7 / 25,7 | 2,75 / 3,09 / 2,78 | 3,07 / 3,18 / 3,07 |
| hotspot · medium | 29,4 / 31,5 / 30,6 | 2,90 / 3,02 / 2,94 | 3,27 / 3,04 / 2,98 |
| hotspot · high | 18,8 / 20,1 / 14,8 | **6,80 / 3,36 / 0,77** | 7,52 / 3,48 / 0,95 |

**Leitura:**
- Por cópia, a ordem segue a carga (high > medium ≈ low), e a inversão some.
- No uniforme low/medium, o P95 por cópia é o tempo no ar do frame: não há fila nem backoff na AC VO.
- No hotspot medium/low, só ~3 dos 25–31 ms são canal; o resto é espera pela repetição.
- O ganho da emergency aparece no hotspot high (0,77 contra 3,36 no EDCA e 6,80 no DCF). No hotspot medium/low ela fica igual a EDCA/DCF também por cópia.

Esta seção substitui as estimativas indiretas da versão anterior (inferir a cópia pelo valor, subtrair J/4, limites [P95 − J, P95]).

## 6. A adicionar no texto do mestrado (pós-defesa)

Nenhum `.tex` foi alterado nesta revisão. Lista do que entra e onde:

1. **Cap. 5, §Metrics and Aggregation** (`chapters/5-chapter.tex`, ~l. 77): definir duas métricas complementares à idade do alerta. *Per-copy Voice delay*: reception time minus the application send time of the received copy (queueing + contention + airtime). *MAC access delay*: MAC transmission minus application send, over all copies. Explicar o pareamento app↔MAC (FIFO, broadcast sem retry) e que nenhuma simulação nova foi necessária. Deixar claro que a idade do alerta continua sendo a métrica comparada com os 25 ms da TS 22.186.
2. **Cap. 4, tabela de perfis** (`chapters/4-chapter.tex`, ~l. 550–562): uma frase dizendo que o perfil muda junto o gerador (cadência, cópias, gap, jitter) e o tamanho do frame de alerta (150/180/260 B). Por isso a idade do alerta não se compara entre perfis, e o atraso por cópia inclui um tempo no ar que depende do perfil.
3. **Cap. 5, piso uniforme** (`chapters/5-chapter.tex`, ~l. 395–406, e a legenda de `tab:eval:heavy_p95`): complementar "Voice P95 stays on the generator's dispatch-jitter floor" com o valor por cópia (0,18–0,56 ms ≈ tempo no ar).
4. **Cap. 5, §Effect of the alert burst cadence** (`tab:eval:hotspot_dose`, ~l. 267–300): nova coluna ou tabela com o P95 por cópia por perfil, mais o parágrafo "the high profile shows a lower alert age by construction; per copy, it is the slowest, as expected", e a explicação da espera por Δ.
5. **Cap. 5, §Limitations** (~l. 567): o atraso por cópia conta só as cópias entregues (o acesso MAC cobre todas) e inclui o tempo no ar, que varia com o payload do perfil.
6. **Figura candidata:** a decomposição canal + gerador do Backup P (`scripts/plot_vo_age_decomposition.py IN.npz OUT.svg`, com os totais iguais às médias de `tab:eval:hotspot_dose`). Para o texto em inglês, trocar os rótulos (*channel*, *generator*). Ela entra no §Effect of the alert burst cadence, junto com o item 4.
7. Opcional: uma figura de densidade por cópia ao lado de `fig:eval:vo_density` (`scripts/plot_vo_delay_density.py` lê o `.npz`).

**Regenerar:**

```bash
python3 scripts/extract_vo_per_copy_delay.py /tmp/vo_per_copy.npz scripts/out/vo_per_copy_summary.csv \
  ../veins-inet-qos/veins_qos/simulations/veins_inet_highway_heavy/results \
  ../veins-inet-qos/veins_qos/simulations/veins_inet_highway_light/results
```

A dashboard Rust (`veins-inet-qos/kpi_dashboard`) mostra as mesmas métricas: colunas *VO per-copy P95* e *VO MAC access P95*, e o modo *Voice (per copy)* na distribuição. Ela tira a média do P95 de cada semente, enquanto o script junta as amostras das sementes, então os valores podem diferir um pouco.
