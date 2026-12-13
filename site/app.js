// @ts-check
const menuControl = document.querySelector('.menu-button');
const navigation = document.querySelector('#site-nav');

if (menuControl instanceof HTMLButtonElement && navigation instanceof HTMLElement) {
  const menuButton = menuControl;
  const header = navigation.closest('.site-header');
  const isOpen = () => menuButton.getAttribute('aria-expanded') === 'true';

  /** @param {boolean} open */
  function setMenu(open) {
    menuButton.setAttribute('aria-expanded', String(open));
  }

  menuButton.addEventListener('click', () => {
    setMenu(!isOpen());
    if (isOpen()) navigation.querySelector('a')?.focus();
  });
  header?.addEventListener('focusout', (event) => {
    if (event instanceof FocusEvent && !header.contains(event.relatedTarget instanceof Node ? event.relatedTarget : null)) setMenu(false);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && isOpen()) {
      setMenu(false);
      menuButton.focus();
    }
  });
  document.addEventListener('pointerdown', (event) => {
    if (event.target instanceof Node && !header?.contains(event.target)) setMenu(false);
  });
  const viewport = new ResizeObserver(() => {
    if (!menuButton.getClientRects().length) setMenu(false);
  });
  viewport.observe(menuButton);
}

const search = document.querySelector('.site-map-search');
const searchInput = document.querySelector('#page-search');
const resultStatus = search?.querySelector('[role="status"]');
const entries = document.querySelectorAll('#site-map > li');

if (search instanceof HTMLFormElement && searchInput instanceof HTMLInputElement && resultStatus) {
  const query = searchInput;
  const searchStatus = resultStatus;
  function filterPages() {
    const terms = query.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const entry of entries) {
      if (!(entry instanceof HTMLElement)) continue;
      const text = (entry.textContent ?? '').toLowerCase();
      entry.hidden = !terms.every((term) => text.includes(term));
      if (!entry.hidden) count++;
    }
    searchStatus.textContent = count ? `${count} of ${entries.length} pages` : 'No matching pages. Try a different search.';
  }

  search.hidden = false;
  search.addEventListener('submit', (event) => event.preventDefault());
  search.addEventListener('input', filterPages);
  search.addEventListener('reset', () => {
    query.value = '';
    filterPages();
    query.focus();
  });
  filterPages();
}

/** @param {HTMLElement} terminal */
function setupReplay(terminal) {
  const transcript = terminal.querySelector('pre');
  const content = transcript?.querySelector('code');
  const controls = terminal.querySelector('.window-status');
  const select = controls?.querySelector('select');
  const [button, restart] = controls?.querySelectorAll('button') ?? [];
  if (!transcript || !content || !(controls instanceof HTMLElement) || !select || !button || !restart) return;
  const output = transcript;
  const code = content;
  const picker = select;
  const lines = Array.from(code.children);
  if (!lines.length) return;
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  /** @type {number | undefined} */
  let timer;
  /** @type {Generator<number, void, unknown>} */
  let playback;

  /** @param {Element} line */
  const command = line => line.querySelector('.prompt')?.nextSibling?.textContent?.trim() ?? '';
  lines.forEach((line, index) => {
    const name = command(line);
    if (name) picker.add(new Option(name, String(index)));
  });

  // Type the commands, then print their recorded answers as a terminal would.
  function* session(start = 1) {
    while (true) {
      code.replaceChildren(lines[0].cloneNode(true));
      output.scrollTop = 0;
      for (const source of lines.slice(start)) {
        const line = source.cloneNode(false);
        const prompt = source.querySelector('.prompt')?.cloneNode(true);
        if (prompt) line.appendChild(prompt);
        code.append(line);
        yield 220;
        const text = command(source);
        const typed = document.createTextNode(' ');
        line.appendChild(typed);
        for (const character of text) {
          typed.appendData(character);
          yield 48;
        }
        const answer = source.querySelector('.dim');
        if (answer) {
          yield 250;
          const printed = answer.cloneNode(false);
          line.appendChild(document.createTextNode('\n'));
          line.appendChild(printed);
          for (const [index, row] of (answer.textContent ?? '').split('\n').entries()) {
            printed.appendChild(document.createTextNode((index ? '\n' : '') + row));
            yield 55;
          }
          yield 950;
        }
      }
      yield 5000;
      start = 1;
    }
  }

  function advance() {
    const delay = playback.next().value;
    output.scrollTop = output.scrollHeight;
    timer = window.setTimeout(advance, Number(delay));
  }

  /** @param {boolean} playing */
  function setPlaying(playing) {
    clearTimeout(timer);
    terminal.classList.toggle('is-playing', playing);
    button.textContent = playing ? 'Pause' : 'Resume';
    if (playing) {
      picker.selectedIndex = 0;
      advance();
    }
  }

  function restartReplay() {
    playback = session();
    setPlaying(true);
  }

  // Read the original transcript at rest. Play starts at the requested command.
  function showTranscript(index = 0) {
    setPlaying(false);
    button.textContent = 'Play';
    code.replaceChildren(...lines);
    picker.value = index ? String(index) : '';
    output.scrollTop = lines[index].getBoundingClientRect().top - lines[0].getBoundingClientRect().top;
    playback = session(index || 1);
  }

  const configureReplay = () => motion.matches ? showTranscript() : restartReplay();
  const pause = () => {
    if (terminal.classList.contains('is-playing')) setPlaying(false);
  };
  picker.addEventListener('change', () => showTranscript(Number(picker.value)));
  button.addEventListener('click', () => setPlaying(!terminal.classList.contains('is-playing')));
  restart.addEventListener('click', restartReplay);
  output.addEventListener('wheel', pause, { passive: true });
  output.addEventListener('touchmove', pause, { passive: true });
  output.addEventListener('keydown', event => {
    if (['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End', ' '].includes(event.key)) pause();
  });
  motion.addEventListener('change', configureReplay);
  controls.hidden = false;
  configureReplay();
}

const replay = document.querySelector('[data-terminal]');
if (replay instanceof HTMLElement) setupReplay(replay);

const verificationCommand = document.querySelector('[data-verification-command]');
const copyControl = document.querySelector('.verify-copy');
const copyButton = copyControl?.querySelector('button');
const copyStatus = copyControl?.querySelector('[role="status"]');

if (copyControl instanceof HTMLElement && copyButton && copyStatus && verificationCommand && navigator.clipboard) {
  copyControl.hidden = false;
  copyButton.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(verificationCommand.textContent ?? '');
      copyStatus.textContent = 'Command copied.';
    } catch {
      copyStatus.textContent = 'Select the command to copy it manually.';
    }
  });
}
