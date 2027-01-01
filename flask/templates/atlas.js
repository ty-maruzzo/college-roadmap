(() => {
  const el = id => document.getElementById(id);
  const {rows, progress, selected, demo} = JSON.parse(el('atlas-data').textContent);
  const categories = {1:'Physics Foundations', 2:'Computer Science', 3:'Linux and Networking', 4:'Software Development'};
  const subjects = {M:'Mathematics', F:'Physics', P:'Python', CS:categories[2], LN:categories[3], WD:categories[4]};
  const subjectOf = n => n.code.replace(/\d.*$/, '');
  if (rows.some(n => subjectOf(n) === 'C')) subjects.C = 'Notes';
  const tracks = Object.fromEntries(Object.keys(subjects).map(key => [
    key, rows.filter(n => subjectOf(n) === key).sort((a,b) => a.code.localeCompare(b.code))
  ]));
  const make = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  const key = 'atlas-foundations-v1';
  let state = progress;
  if (demo) {
    try { state = JSON.parse(localStorage.getItem(key)) || {}; }
    catch { el('saved').textContent = 'Demo · Session only'; }
  }
  const status = n => state[n.id] || 'new';
  const done = list => list.filter(n => status(n) === 'done').length;
  const resume = list => list.find(n => status(n) === 'studying') || list.find(n => status(n) === 'new') || list[0];
  const byHash = () => rows.find(n => n.code === location.hash.slice(1));
  let current = byHash() || rows.find(n => n.id === selected) || resume(rows);
  const label = n => n.category > 1 ? 'C' + n.category + '-' + n.code.slice(2) : 'C1-' + String(n.id).padStart(2,'0');
  const search = el('search');
  const choose = (n, focus = false) => {
    current = n;
    search.value = '';
    if (location.hash !== '#' + n.code) {
      try { history.pushState(null, '', '#' + n.code); } catch {}
    }
    draw();
    if (focus && window.matchMedia('(max-width:850px)').matches) {
      el('lesson').focus({preventScroll:true});
      el('lesson').scrollIntoView();
    }
  };
  const resource = ([url,name], course) => {
    const link = make('a', '', 'resource');
    link.href = url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    const icon = make('span', '', course ? 'symbol course' : 'symbol');
    const lines = course ? 'M2 9 12 4 22 9 12 14Z M6 11V17Q12 21 18 17V11 M22 9V16' :
      'M12 6Q7 3 2 5V19Q7 17 12 20Q17 17 22 19V5Q17 3 12 6V20';
    icon.innerHTML = '<svg width="21" height="21" aria-hidden="true" viewBox="0 0 24 24"><path d="' + lines + '" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>';
    const [provider, title] = name.split(' · ');
    const host = new URL(url).hostname.replace(/^www\./,'');
    const text = make('div',title || name);
    const origin = title ? provider + (host === 'coursera.org' && provider !== 'Coursera' ? ' · Coursera' : '') : host;
    text.append(make('small',origin));
    link.append(icon,text);
    return link;
  };
  function drawMap() {
    const term = search.value.toLowerCase().trim();
    const track = tracks[subjectOf(current)];
    const groups = [...new Set(track.map(n => n.group))];
    const index = groups.indexOf(current.group);
    el('chapter').replaceChildren(...groups.map(g => new Option(g,g,false,g===current.group)));
    el('section-number').textContent = 'Section ' + (index+1) + ' of ' + groups.length;
    document.querySelector('.chapter').hidden = !!term;
    const matches = term ? rows.filter(n => [label(n),n.code,n.group,n.title,...n.links.flat(),...n.courses.flat()]
      .join(' ').toLowerCase().includes(term)) : track.filter(n => n.group === current.group);
    el('results').hidden = !term;
    el('results').textContent = matches.length ? matches.length + ' matching topics' : 'No matching topics. Try another search.';
    el('path').replaceChildren(...matches.map(n => {
      const b = make('button','','node');
      b.setAttribute('aria-current',String(n===current));
      b.setAttribute('aria-label', n.code + ' ' + n.title + ', ' + status(n));
      b.append(make('small',n.code),make('span',n.title),make('span',status(n)==='done'?'✓':'','mark '+status(n)));
      b.onclick = () => choose(n,true);
      return b;
    }));
    const change = group => {
      choose(resume(track.filter(n => n.group===group)));
      el('map').scrollIntoView({block:'start'});
    };
    el('chapter').onchange = event => change(event.target.value);
    el('prev-section').disabled = index===0 || !!term;
    el('next-section').disabled = index===groups.length-1 || !!term;
    el('prev-section').onclick = () => change(groups[index-1]);
    el('next-section').onclick = () => change(groups[index+1]);
  }
  function draw() {
    const subject = subjectOf(current);
    el('bar').value = done(rows);
    el('total').textContent = done(rows) + ' / ' + rows.length + ' complete';
    const category = current.category;
    el('category-number').textContent = 'Category ' + category;
    el('category-title').textContent = categories[category];
    document.title = 'Atlas · ' + categories[category];
    el('categories').replaceChildren(...Object.entries(categories).map(([id, name]) => {
      const list = rows.filter(n => n.category === Number(id));
      const button = make('button', 'C' + id + ' · ' + name);
      button.setAttribute('aria-pressed', String(category === Number(id)));
      button.append(make('span', done(list) + ' / ' + list.length));
      button.onclick = () => choose(list.includes(current) ? current : resume(list));
      return button;
    }));
    if (!demo) {
      el('notebook').hidden = category !== 1;
      el('cs-source').hidden = category !== 2;
      el('ln-source').hidden = category !== 3;
      el('wd-source').hidden = category !== 4;
    }
    el('subjects').hidden = category !== 1;
    const activeSubjects = Object.keys(subjects).filter(s => tracks[s][0].category === category);
    el('subjects').replaceChildren(...activeSubjects.map(s => {
      const b = make('button',subjects[s]);
      b.setAttribute('aria-pressed',String(s===subject));
      b.append(make('span',done(tracks[s]) + ' / ' + tracks[s].length));
      b.onclick = () => choose(s === subject ? current : resume(tracks[s]));
      return b;
    }));
    drawMap();
    el('id-label').textContent = label(current) + '  /  ' + current.code + ' · ' + subjects[subject];
    el('title').textContent = current.title;
    for (const b of document.querySelectorAll('[data-state]')) {
      b.setAttribute('aria-pressed',String(b.dataset.state === status(current)));
    }
    const panel = el('resources');
    panel.replaceChildren();
    if (current.practice) panel.append(make('h3','Practice'), make('p',current.practice));
    if (current.category === 3) {
      panel.append(make('h3','Sources'),...current.courses.map(r => resource(r,true)));
      if (current.links.length) panel.append(make('h3','Further reading'),...current.links.map(r => resource(r,false)));
    } else {
      if (current.links.length) panel.append(make('h3','Subnodes'),...current.links.map(r => resource(r,false)));
      if (current.courses.length) panel.append(make('h3',current.category === 2 || current.category === 4 ? 'Section reading' : 'Related courses'),...current.courses.map(r => resource(r,true)));
    }
    const extra = el('extra');
    extra.replaceChildren();
    if (current.notes.length || current.supporting) {
      const details = make('details');
      const list = make('ul');
      list.append(...current.notes.map(note => make('li',note)));
      details.append(make('summary','Foundation notes · ' + current.hours + ' h review'),list);
      // The Flask template escapes the note text before serialization.
      details.insertAdjacentHTML('beforeend',current.supporting);
      extra.append(details);
    }
    const track = tracks[subject], next = track[track.indexOf(current)+1];
    el('next-topic').disabled = !next;
    el('next-topic').onclick = () => choose(next,true);
  }
  const buttons = [...document.querySelectorAll('[data-state]')];
  for (const b of buttons) b.onclick = async () => {
    const n = current, value = b.dataset.state;
    buttons.forEach(btn => btn.disabled = true);
    try {
      if (demo) {
        state[n.id] = value;
        try {
          localStorage.setItem(key,JSON.stringify(state));
          el('saved').textContent = 'Demo · Saved in this browser';
        } catch { el('saved').textContent = 'Demo · Session only'; }
      } else {
        const r = await fetch('/topic/' + n.id,{method:'POST',headers:{Accept:'application/json'},body:new URLSearchParams({status:value})});
        if (!r.ok) throw Error();
        state = (await r.json()).progress;
        el('saved').textContent = 'Saved on server';
      }
      draw();
    } catch { el('saved').textContent = 'Could not save progress. Try again.'; }
    finally { buttons.forEach(btn => btn.disabled = false); }
  };
  search.addEventListener('input',drawMap);
  el('back-map').onclick = () => el('map').scrollIntoView();
  window.addEventListener('popstate',() => {
    current = byHash() || rows.find(n => n.id===selected) || resume(rows);
    search.value = '';
    draw();
  });
  if (location.hash === '#readiness') {
    const notebook = document.querySelector('.notebook');
    if (notebook) notebook.open = true;
  }
  draw();
})();
