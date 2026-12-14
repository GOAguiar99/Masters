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
| 33 (Implicações) | Removido o marcador "hotspot medium/low 29–31 (todas)" e a frase correspondente no rodapé e nas notas. O rodapé diz agora que os valores contam desde o evento e que o piso uniforme é o deslocamento do gerador. O slide passou de 7 para 6 passos. | Num slide de recomendações, o número aparecia sem contexto e parecia erro de aplicação. O dado e a explicação continuam no slide 29. |

### Dissertação (edições locais que já existiam antes desta revisão)

- `−30%` → `−29%` nas perdas Voice por colisão, emergency contra EDCA, em `beforetext/beforetext.tex` (Resumo e Abstract), `chapters/0-Intro.tex`, `chapters/5-chapter.tex` e `chapters/6-chapter.tex`. Conferido: 17,8/25,2 = 0,706 → −29,4%. No cap. 5 o conflito com o upstream foi resolvido mantendo também a nova referência à figura de densidade (`fig:eval:vo_density`).
- `Figs/fig_07_v2x_control_actions_by_load_highway_heavy.{pdf,svg}`: figura regenerada encontrada sem commit; a origem da mudança não foi verificada nesta revisão. **Revisar antes de aprovar.**

## 4. Pendências (não feitas neste PR)

- A apresentação ainda diz **−30%** (título do slide 27, slide "Para ler" e notas), enquanto o texto agora diz −29%.
- O slide 33 ainda mostra "uniforme medium/low 4,6–4,9" ao lado de "uniforme high 2,2", com a mesma inversão aparente (explicada pelo rodapé: J = 5 contra 2 ms).
- O texto do cap. 5 explica o piso uniforme, mas não diz explicitamente que os atrasos de perfis diferentes não são comparáveis entre si.

## 5. Recalcular com os traces existentes

O `.vec` guarda só `voEndToEndDelay` = chegada − t₀ por alerta aceito, sem o instante de envio nem o índice da cópia. Então **não dá para remover o offset exatamente, amostra por amostra**, com os dados atuais.

Dá para fazer com os traces atuais (`scripts/extract_vo_delay_vec.py`):

- **Inferir a cópia aceita pelo próprio valor.** A cópia *i* sai em [iΔ − J, iΔ + J]; com atraso de rede abaixo de ~1–2 ms, as janelas não se sobrepõem (high: 0–2, 3–7, 8–12 ms…; medium: 0–5, 10–20 ms…; low: 0–5, 15–25 ms…). No high a folga entre janelas é de só 1 ms, então ali a classificação é aproximada. Isso dá a fração de alertas que precisaram da 1ª, 2ª, 3ª… cópia por política e perfil. É a medida que mostra diretamente que o P95 de medium/low vem da repetição.
- **Média aproximada sem o jitter da cópia 0**: subtrair J/4 das amostras aceitas na cópia 0 (E[max(0, U(−J, J))] = J/4).
- **Limites**: o P95 sem offset fica em [P95 − J, P95].

Exato, só rodando de novo: carimbar nas cópias o instante real de envio da cópia 0 (já sorteado em `sendBurst`) e emitir um sinal `voE2eDelayFromFirstSend`. São ~10 linhas em `CrashBurstApp.cc`/`CritPacketSender.cc`, mais rodar de novo a matriz (30 configurações × 3 sementes + 45 hotspot). Deixado para depois da defesa.
