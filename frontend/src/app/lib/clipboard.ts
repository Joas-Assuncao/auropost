/**
 * Cópia para a área de transferência.
 *
 * `copyHtml` escreve o flavor `text/html`, que é o que faz o conteúdo colar
 * **formatado** em compositores rich text (Gmail, Outlook, Apple Mail) em vez
 * de colar o código-fonte. É o equivalente programático de abrir o arquivo no
 * navegador e dar Ctrl+A / Ctrl+C.
 */

export async function copyText(text: string): Promise<void> {
  if (navigator.clipboard?.writeText) {
    await navigator.clipboard.writeText(text);
    return;
  }
  copyViaExecCommand(text, false);
}

export async function copyHtml(html: string, plainFallback: string): Promise<void> {
  if (typeof ClipboardItem !== 'undefined' && navigator.clipboard?.write) {
    await navigator.clipboard.write([
      new ClipboardItem({
        'text/html': new Blob([html], { type: 'text/html' }),
        'text/plain': new Blob([plainFallback], { type: 'text/plain' }),
      }),
    ]);
    return;
  }
  copyViaExecCommand(html, true);
}

/**
 * Fallback para navegadores sem `ClipboardItem`: seleciona um nó
 * contenteditable fora da tela e usa `document.execCommand('copy')`, que
 * preserva a formatação quando o conteúdo é HTML renderizado.
 */
function copyViaExecCommand(content: string, asHtml: boolean): void {
  const container = document.createElement('div');
  if (asHtml) {
    container.innerHTML = content;
  } else {
    container.textContent = content;
  }
  container.setAttribute('contenteditable', 'true');
  container.style.position = 'fixed';
  container.style.left = '-9999px';
  container.style.top = '0';
  document.body.appendChild(container);

  const selection = window.getSelection();
  const range = document.createRange();
  range.selectNodeContents(container);
  selection?.removeAllRanges();
  selection?.addRange(range);

  try {
    document.execCommand('copy');
  } finally {
    selection?.removeAllRanges();
    document.body.removeChild(container);
  }
}
