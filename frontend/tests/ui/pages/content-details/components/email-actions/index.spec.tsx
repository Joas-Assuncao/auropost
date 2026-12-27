import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EmailActions } from '@pages/content-details/components/email-actions';

const HTML = '<html><body><h1>Novidades</h1></body></html>';
const SUBJECT = 'Novidades da semana';
const PLAIN_TEXT = 'Novidades da semana em texto puro.';

const copyHtmlMock = vi.hoisted(() => vi.fn());
const copyTextMock = vi.hoisted(() => vi.fn());

vi.mock('@lib/clipboard', () => ({
  copyHtml: copyHtmlMock,
  copyText: copyTextMock,
}));

function rowFor(label: string): HTMLElement {
  return screen.getByText(label).closest('li') as HTMLElement;
}

describe('Component: EmailActions', () => {
  beforeEach(() => {
    copyHtmlMock.mockResolvedValue(undefined);
    copyTextMock.mockResolvedValue(undefined);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('renders all four copy actions with their hints', () => {
    render(<EmailActions html={HTML} subject={SUBJECT} plainText={PLAIN_TEXT} />);

    expect(screen.getByText('Copy formatted email')).toBeInTheDocument();
    expect(screen.getByText('Copy HTML code')).toBeInTheDocument();
    expect(screen.getByText('Copy subject line')).toBeInTheDocument();
    expect(screen.getByText('Copy plain text')).toBeInTheDocument();
    expect(screen.getByText(/paste straight into gmail/i)).toBeInTheDocument();
  });

  it('copies the rendered html with a plain-text fallback for the formatted action', async () => {
    const user = userEvent.setup();
    render(<EmailActions html={HTML} subject={SUBJECT} plainText={PLAIN_TEXT} />);

    await user.click(within(rowFor('Copy formatted email')).getByRole('button'));

    expect(copyHtmlMock).toHaveBeenCalledWith(HTML, PLAIN_TEXT);
  });

  it('copies the raw html source for the html action', async () => {
    const user = userEvent.setup();
    render(<EmailActions html={HTML} subject={SUBJECT} plainText={PLAIN_TEXT} />);

    await user.click(within(rowFor('Copy HTML code')).getByRole('button'));

    expect(copyTextMock).toHaveBeenCalledWith(HTML);
  });

  it('copies the subject line', async () => {
    const user = userEvent.setup();
    render(<EmailActions html={HTML} subject={SUBJECT} plainText={PLAIN_TEXT} />);

    await user.click(within(rowFor('Copy subject line')).getByRole('button'));

    expect(copyTextMock).toHaveBeenCalledWith(SUBJECT);
  });

  it('copies the plain text version', async () => {
    const user = userEvent.setup();
    render(<EmailActions html={HTML} subject={SUBJECT} plainText={PLAIN_TEXT} />);

    await user.click(within(rowFor('Copy plain text')).getByRole('button'));

    expect(copyTextMock).toHaveBeenCalledWith(PLAIN_TEXT);
  });

  it('shows copied feedback on the clicked action only', async () => {
    const user = userEvent.setup();
    render(<EmailActions html={HTML} subject={SUBJECT} plainText={PLAIN_TEXT} />);

    await user.click(within(rowFor('Copy HTML code')).getByRole('button'));

    expect(within(rowFor('Copy HTML code')).getByRole('button')).toHaveTextContent('Copied!');
    expect(within(rowFor('Copy subject line')).getByRole('button')).toHaveTextContent('Copy');
  });

  it('disables the plain text action when there is no plain text', () => {
    render(<EmailActions html={HTML} subject={SUBJECT} plainText="" />);

    expect(within(rowFor('Copy plain text')).getByRole('button')).toBeDisabled();
  });

  it('shows an error when copying fails', async () => {
    copyHtmlMock.mockRejectedValue(new Error('denied'));
    const user = userEvent.setup();
    render(<EmailActions html={HTML} subject={SUBJECT} plainText={PLAIN_TEXT} />);

    await user.click(within(rowFor('Copy formatted email')).getByRole('button'));

    expect(screen.getByRole('alert')).toHaveTextContent(/couldn't copy/i);
  });
});
