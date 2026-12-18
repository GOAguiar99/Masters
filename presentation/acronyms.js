/* Siglas da apresentação.
 *
 * Cada slide recebe, no rodapé, uma legenda "Siglas" com as siglas que aparecem
 * nele e não foram explicadas nos últimos GAP slides (na 1ª vez, sempre). Um slide de apêndice "Siglas" lista
 * todas. Para acrescentar ou corrigir uma sigla, edite só a tabela abaixo:
 *   [sigla, expansão, explicação curta (opcional)]
 * Slides ignorados: os com classe "nochrome" (capa, encerramento) e a biografia (#s-bio).
 * Este arquivo precisa ser carregado ANTES do deck.js.
 */
(function () {
  const G = [
    ['V2X', 'Vehicle-to-Everything', 'veículo com veículos, via e pedestres'],
    ['V2V', 'Vehicle-to-Vehicle', 'comunicação direta entre veículos'],
    ['IEEE', 'Institute of Electrical and Electronics Engineers', 'publica o 802.11 (Wi-Fi)'],
    ['ETSI', 'European Telecommunications Standards Institute', 'normas europeias de telecom'],
    ['3GPP', '3rd Generation Partnership Project', 'padroniza o celular (4G, 5G)'],
    ['EN', 'European Norm', ''],
    ['TS', 'Technical Specification', ''],
    ['RFC', 'Request for Comments', 'documento da IETF'],
    ['DENM', 'Decentralized Environmental Notification Message', 'aviso de evento perigoso'],
    ['CAM', 'Cooperative Awareness Message', 'mensagem periódica de estado do veículo'],
    ['BSM', 'Basic Safety Message', 'a CAM dos EUA'],
    ['ITS', 'Intelligent Transport Systems', ''],
    ['ITS-G5', 'ITS em 5 GHz', 'V2X europeu sobre 802.11p'],
    ['DSRC', 'Dedicated Short-Range Communications', 'V2X dos EUA sobre 802.11p'],
    ['WAVE', 'Wireless Access in Vehicular Environments', 'pilha IEEE 1609 dos EUA'],
    ['NR-V2X', 'New Radio V2X', 'V2X celular 5G'],
    ['TSN', 'Time-Sensitive Networking', 'Ethernet com atraso limitado'],
    ['TAS', 'Time-Aware Shaper', 'portas por tempo do TSN'],
    ['QoS', 'Quality of Service', 'tratamento diferente por classe'],
    ['OCB', 'Outside the Context of a BSS', 'sem ponto de acesso nem associação'],
    ['BSS', 'Basic Service Set', 'rede Wi-Fi com ponto de acesso'],
    ['BSSID', 'BSS Identifier', ''],
    ['AP', 'Access Point', ''],
    ['RSU', 'Roadside Unit', 'unidade de beira de via'],
    ['OMNeT', 'OMNeT++', 'simulador de eventos discretos'],
    ['INET', 'INET Framework', 'protocolos de rede do OMNeT++'],
    ['SUMO', 'Simulation of Urban MObility', 'simulador de trânsito'],
    ['TraCI', 'Traffic Control Interface', 'acopla o SUMO à rede'],
    ['OSI', 'Open Systems Interconnection', 'modelo de referência em 7 camadas'],
    ['MAC', 'Medium Access Control', 'decide quando cada estação transmite'],
    ['PHY', 'Physical layer', 'camada física'],
    ['DCF', 'Distributed Coordination Function', 'acesso básico, sem prioridade'],
    ['EDCA', 'Enhanced Distributed Channel Access', '4 queues de prioridade (802.11e)'],
    ['EDCF', 'Enhanced DCF', 'nome anterior do EDCA'],
    ['HCF', 'Hybrid Coordination Function', 'função que contém o EDCA'],
    ['CSMA/CA', 'Carrier Sense Multiple Access with Collision Avoidance', 'escuta o canal e sorteia backoff'],
    ['DSCP', 'Differentiated Services Code Point', 'marca de prioridade no IP'],
    ['PHB', 'Per-Hop Behavior', 'tratamento por nó de um DSCP'],
    ['EF', 'Expedited Forwarding', 'baixo atraso, DSCP 46'],
    ['MSB', 'Most Significant Bit', ''],
    ['UP', 'User Priority', 'prioridade 0–7 que escolhe a queue'],
    ['AC', 'Access Category', 'queue do EDCA: BK, BE, VI, VO'],
    ['BE', 'Best Effort', 'tráfego comum de fundo'],
    ['VO', 'Voice', 'maior prioridade; o alerta'],
    ['VI', 'Video', '2ª maior prioridade'],
    ['BK', 'Background', 'menor prioridade'],
    ['DIFS', 'DCF Interframe Space', 'espera de canal livre no DCF'],
    ['SIFS', 'Short Interframe Space', 'menor intervalo entre frames'],
    ['AIFS', 'Arbitration Interframe Space', 'DIFS por categoria do EDCA'],
    ['AIFSN', 'AIFS Number', 'slots do AIFS'],
    ['CW', 'Contention Window', 'faixa do sorteio do backoff'],
    ['TXOP', 'Transmission Opportunity', 'tempo de uso do canal ganho'],
    ['ACK', 'Acknowledgement', 'confirmação'],
    ['GCR', 'Groupcast with Retries', 'retransmissão de grupo; exige AP'],
    ['CCH', 'Control Channel', ''],
    ['SCH', 'Service Channel', ''],
    ['DCC', 'Decentralized Congestion Control', 'ajusta taxa e potência (ETSI)'],
    ['OFDM', 'Orthogonal Frequency-Division Multiplexing', 'modulação multiportadora'],
    ['OFDMA', 'Orthogonal Frequency-Division Multiple Access', 'subportadoras divididas pelo AP'],
    ['RU', 'Resource Unit', 'bloco de subportadoras'],
    ['TWT', 'Target Wake Time', 'horários marcados pelo AP'],
    ['TDMA', 'Time-Division Multiple Access', 'slots de tempo reservados'],
    ['TSNCtl', 'TSN Control', 'slots estilo TSN (Feraudo et al.)'],
    ['PRP-MAC', 'Preemptive-Resume Priority MAC', 'preempção com UAV (Li et al.)'],
    ['CFC-MAC', 'Contention-Free Cooperative MAC', 'Linn et al.'],
    ['SkipCCH', 'Skip Control Channel', 'evita bursts CCH/SCH (Garrido et al.)'],
    ['UAV', 'Unmanned Aerial Vehicle', 'drone'],
    ['FSM', 'Finite State Machine', ''],
    ['IP', 'Internet Protocol', ''],
    ['IPv4', 'Internet Protocol v4', ''],
    ['UDP', 'User Datagram Protocol', 'sem conexão'],
    ['TCP', 'Transmission Control Protocol', 'com conexão'],
    ['TX', 'Transmissão', ''],
    ['RX', 'Recepção', ''],
    ['KPI', 'Key Performance Indicator', ''],
    ['SNIR', 'Signal-to-Interference-plus-Noise Ratio', ''],
    ['IC', 'Intervalo de Confiança', ''],
    ['DoS', 'Denial of Service', 'negação de serviço'],
    ['HIL', 'Hardware-in-the-Loop', 'hardware real no laço'],
    ['SBESC', 'Simpósio Brasileiro de Engenharia de Sistemas Computacionais', ''],
  ];

  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&');
  // a sigla vale também no plural (APs, ICs) e antes de "_" (AC_VO); não vale dentro de outra palavra.
  const re = Object.fromEntries(G.map(([k]) =>
    [k, new RegExp('(?<![\\w-])' + esc(k) + '(?:s?(?![\\w-])|(?=_[A-Z]))')]));
  // texto visível do slide, sem notas, estilos e scripts
  const visible = (sec) => {
    const c = sec.cloneNode(true);
    c.querySelectorAll('aside.notes, style, script, .acr').forEach((n) => n.remove());
    // espaço entre elementos: sem isso o kicker gruda no título ("DCFCSMA/CA") e a sigla não é reconhecida
    c.querySelectorAll('*').forEach((n) => n.after(' '));
    return c.textContent.replace(/\s+/g, ' ');
  };
  const line = ([k, ex, d]) =>
    `<span><b>${k}</b> ${ex}${d ? ': ' + d : ''}</span>`;

  // uma sigla volta à legenda quando a última explicação ficou a GAP slides ou mais
  const GAP = 6;
  const slides = [...document.querySelectorAll('section.slide')];
  const last = new Map();
  const used = [];
  slides.forEach((sec, i) => {
    if (sec.classList.contains('nochrome') || sec.id === 's-bio') return;
    const t = visible(sec);
    // data-acr="SIGLA ..." força a sigla na legenda daquele slide, mesmo que tenha aparecido há pouco
    const force = (sec.dataset.acr || '').split(/\s+/).filter(Boolean);
    const here = G.filter(([k]) => re[k].test(t) && (force.includes(k) || !(last.has(k) && i - last.get(k) < GAP)));
    here.forEach((g) => { if (!last.has(g[0])) used.push(g); last.set(g[0], i); });
    if (!here.length) return;
    const div = document.createElement('div');
    div.className = 'acr';
    div.innerHTML = '<i>Siglas</i> ' + here.map(line).join('');
    sec.appendChild(div);
  });
  // com citação no rodapé, a legenda fica logo acima dela
  const place = () => document.querySelectorAll('section.slide > .acr').forEach((a) => {
    const c = a.parentElement.querySelector(':scope > .cite');
    if (c) a.style.bottom = (parseFloat(getComputedStyle(c).bottom) + c.offsetHeight + 4) + 'px';
  });
  place();
  window.addEventListener('load', place);

  // slides de apêndice com todas as siglas usadas, em ordem alfabética
  used.sort((a, b) => a[0].localeCompare(b[0], 'pt', { sensitivity: 'base' }));
  const PER = 42, pages = Math.ceil(used.length / PER);
  let after = slides[slides.length - 1];
  for (let p = 0; p < pages; p++) {
    const g = document.createElement('section');
    g.className = 'slide';
    g.dataset.section = 'Apêndice';
    g.dataset.time = '0';
    g.innerHTML = `<h2><span class="kicker">Apêndice</span>Siglas${pages > 1 ? ` <span class="muted" style="font-size:.6em">(${p + 1}/${pages})</span>` : ''}</h2>` +
      '<div class="gloss">' + used.slice(p * PER, (p + 1) * PER).map(([k, ex, d]) =>
        `<div><b>${k}</b><span>${ex}${d ? ' · <span class="muted">' + d + '</span>' : ''}</span></div>`).join('') + '</div>' +
      '<aside class="notes">Lista das siglas usadas na apresentação.</aside>';
    after.after(g);
    after = g;
  }
})();
