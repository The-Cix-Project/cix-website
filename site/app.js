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

const replay = document.querySelector('[data-terminal]');
const transcript = replay?.querySelector('.terminal-output');
const transcriptCode = transcript?.querySelector('code');
const commandPicker = replay?.querySelector('.terminal-toolbar select');
const [replayControl, restartControl] = replay?.querySelectorAll('button') ?? [];

if (replay && transcript && transcriptCode && replayControl && restartControl) {
  const terminal = replay;
  const output = transcript;
  const code = transcriptCode;
  const button = replayControl;
  const lines = [...code.children];
  const commands = lines.map(line =>
    line.querySelector('.prompt')?.nextSibling?.textContent?.trimEnd() ?? '');

  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  /** @type {number | undefined} */
  let timer;
  let playback = session();

  // Type the commands, then print their recorded answers as a terminal would.
  function* session() {
    while (true) {
      code.replaceChildren(lines[0].cloneNode(true));
      output.scrollTop = 0;
      for (const [index, source] of lines.entries()) {
        if (index === 0) continue;
        const line = source.cloneNode(false);
        const prompt = source.querySelector('.prompt')?.cloneNode(true);
        if (prompt) line.appendChild(prompt);
        code.append(line);
        yield 220;
        const text = commands[index];
        const typed = document.createTextNode('');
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
          for (const row of (answer.textContent ?? '').split('\n')) {
            printed.appendChild(document.createTextNode(row + '\n'));
            yield 55;
          }
          yield 950;
        }
      }
      yield 5000;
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
    button.textContent = playing ? 'Pause replay' : 'Resume replay';
    if (playing) advance();
  }

  function configureReplay() {
    playback = session();
    button.hidden = false;
    restartControl.hidden = false;
    setPlaying(!motion.matches);
    if (motion.matches) {
      button.textContent = 'Play replay';
      code.replaceChildren(...lines);
      output.scrollTop = 0;
    }
  }

  button.addEventListener('click', () => setPlaying(!terminal.classList.contains('is-playing')));
  restartControl.addEventListener('click', () => {
    playback = session();
    setPlaying(true);
  });
  output.addEventListener('wheel', () => {
    if (terminal.classList.contains('is-playing')) setPlaying(false);
  }, { passive: true });
  output.addEventListener('touchmove', () => {
    if (terminal.classList.contains('is-playing')) setPlaying(false);
  }, { passive: true });
  if (commandPicker instanceof HTMLSelectElement) {
    commandPicker.add(new Option('Select a command', ''));
    commands.forEach((command, index) => {
      if (command.trim()) commandPicker.add(new Option(command.trim(), String(index)));
    });
    commandPicker.closest('label')?.removeAttribute('hidden');
    commandPicker.addEventListener('change', () => {
      const line = lines[Number(commandPicker.value)];
      if (!commandPicker.value || !line) return;
      setPlaying(false);
      playback = session();
      button.textContent = 'Play replay';
      code.replaceChildren(...lines);
      output.scrollTop += line.getBoundingClientRect().top - output.getBoundingClientRect().top;
      commandPicker.value = '';
    });
  }

  motion.addEventListener('change', configureReplay);
  configureReplay();
}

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
