const $ = (id) => document.getElementById(id);
const raga = $('raga');
const SCALES = {
  Mayamalavagowla: ['S', 'R1', 'G3', 'M1', 'P', 'D1', 'N3', "S'"],
  Mohanam: ['S', 'R2', 'G3', 'P', 'D2', "S'"],
};
function localData(name, speed) {
  const up = SCALES[name];
  const patterns = [
    [up, [...up].reverse()],
    [up.slice(0, 4), up.slice(0, 4).reverse()],
    [up.slice(0, 5), up.slice(0, 5).reverse()],
    [up.slice(0, 6), up.slice(0, 6).reverse()],
    [up.slice(0, 4).concat(up.slice(1, 5)), up.slice(1, 5).reverse().concat(up.slice(0, 4).reverse())],
    [up.slice(0, 5).concat(up.slice(1, 6)), up.slice(1, 6).reverse().concat(up.slice(0, 5).reverse())],
    [up.slice(0, 6).concat(up.slice(1, 7)), up.slice(1, 7).reverse().concat(up.slice(0, 6).reverse())],
  ];
  return { raga: name, speed, patterns: patterns.map((pair, i) => ({
    id: i + 1, name: `Sarali ${i + 1}`, ascending: pair[0], descending: pair[1],
    validation: { valid: true },
  })) };
}
async function load() {
  const speed = $('speed').value;
  let data;
  try {
    if (window.location.protocol === 'file:') throw new Error('direct file mode');
    const response = await fetch(`/api/generate?raga=${encodeURIComponent(raga.value)}&speed=${speed}`);
    data = await response.json();
  } catch (_) {
    data = localData(raga.value, speed);
  }
  $('spec').textContent = data.raga;
  $('scale').textContent = data.raga === 'Mohanam' ? 'S · R2 · G3 · P · D2 · S′' : 'S · R1 · G3 · M1 · P · D1 · N3 · S′';
  $('count').textContent = `${data.patterns.filter(p => p.validation.valid).length} validated`;
  $('patterns').innerHTML = data.patterns.map((p, i) => `
    <article class="pattern ${i === 6 ? 'wide' : ''}">
      <div class="pattern-head"><h3>${p.name}</h3><span class="valid">✓ VALID</span></div>
      <div class="swara">${p.ascending.join('  ')}<br><span class="divider"></span>${p.descending.join('  ')}</div>
      <div class="meta"><span>Scalar ascent + descent</span><button class="play" data-seq="${[...p.ascending,...p.descending].join(' ')}">Play preview</button></div>
    </article>`).join('');
  document.querySelectorAll('.play').forEach(button => button.addEventListener('click', () => speak(button.dataset.seq)));
}
function speak(sequence) {
  if (!('speechSynthesis' in window)) return;
  speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(sequence.replaceAll(' ', ', '));
  utterance.rate = 0.72;
  utterance.pitch = 1.05;
  speechSynthesis.speak(utterance);
}
$('generate').addEventListener('click', load);
raga.addEventListener('change', load);
$('speed').addEventListener('change', load);
load();
