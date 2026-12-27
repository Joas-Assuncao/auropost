import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { SubjectVariants } from '@pages/content-details/components/subject-variants';

describe('Component: SubjectVariants', () => {
  it('renders the primary subject and all variants', () => {
    render(
      <SubjectVariants
        subject="Assunto principal"
        variants={['Variante A', 'Variante B']}
        selectedIndex={0}
        onSelect={vi.fn()}
      />,
    );

    expect(screen.getByText('Assunto principal')).toBeInTheDocument();
    expect(screen.getByText('Variante A')).toBeInTheDocument();
    expect(screen.getByText('Variante B')).toBeInTheDocument();
  });

  it('highlights the option at selectedIndex', () => {
    render(
      <SubjectVariants
        subject="Assunto principal"
        variants={['Variante A']}
        selectedIndex={0}
        onSelect={vi.fn()}
      />,
    );

    const primaryButton = screen.getByText('Assunto principal');
    expect(primaryButton.className).toContain('border-primary');
  });

  it('calls onSelect with the clicked option index', async () => {
    const user = userEvent.setup();
    const onSelect = vi.fn();
    render(
      <SubjectVariants
        subject="Assunto principal"
        variants={['Variante A']}
        selectedIndex={0}
        onSelect={onSelect}
      />,
    );

    await user.click(screen.getByText('Variante A'));

    expect(onSelect).toHaveBeenCalledWith(1);
  });

  it('renders only plain text with no button when there are no variants', () => {
    render(
      <SubjectVariants subject="Único assunto" variants={[]} selectedIndex={0} onSelect={vi.fn()} />,
    );

    expect(screen.getByText('Único assunto')).toBeInTheDocument();
    expect(screen.queryByRole('button')).not.toBeInTheDocument();
  });
});
