import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EmailPreview } from '@pages/content-details/components/email-preview';

const HTML = '<html><body><h1>Hello</h1></body></html>';

describe('Component: EmailPreview', () => {
  it('renders an iframe with the given html as srcDoc', () => {
    const { container } = render(<EmailPreview html={HTML} />);

    const iframe = container.querySelector('iframe');
    expect(iframe).not.toBeNull();
    expect(iframe?.getAttribute('srcdoc')).toBe(HTML);
  });

  it('sandboxes the iframe with no permissions', () => {
    const { container } = render(<EmailPreview html={HTML} />);

    const iframe = container.querySelector('iframe');
    expect(iframe?.getAttribute('sandbox')).toBe('');
  });

  it('defaults to desktop viewport', () => {
    const { container } = render(<EmailPreview html={HTML} />);

    const iframe = container.querySelector('iframe') as HTMLIFrameElement;
    expect(iframe.style.width).toBe('100%');
  });

  it('switches to mobile viewport width when mobile is clicked', async () => {
    const user = userEvent.setup();
    const { container } = render(<EmailPreview html={HTML} />);

    await user.click(screen.getByText('Mobile'));

    const iframe = container.querySelector('iframe') as HTMLIFrameElement;
    expect(iframe.style.width).toBe('375px');
  });
});
