import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Button } from '@components/button';

describe('Component: Button', () => {
  describe('rendering', () => {
    it('renders children correctly', () => {
      // Arrange & Act
      render(<Button>Click me</Button>);

      // Assert
      expect(screen.getByRole('button', { name: 'Click me' })).toBeInTheDocument();
    });

    it('applies primary variant by default', () => {
      // Arrange & Act
      render(<Button>Primary</Button>);

      // Assert
      const button = screen.getByRole('button');
      expect(button.className).toContain('bg-primary-container');
    });

    it('applies outline variant when specified', () => {
      // Arrange & Act
      render(<Button variant="outline">Outline</Button>);

      // Assert
      const button = screen.getByRole('button');
      expect(button.className).toContain('border');
    });
  });

  describe('loading state', () => {
    it('shows loading text when isLoading is true', () => {
      // Arrange & Act
      render(<Button isLoading>Submit</Button>);

      // Assert
      expect(screen.getByText('Loading...')).toBeInTheDocument();
    });

    it('is disabled when isLoading is true', () => {
      // Arrange & Act
      render(<Button isLoading>Submit</Button>);

      // Assert
      expect(screen.getByRole('button')).toBeDisabled();
    });
  });

  describe('interactions', () => {
    it('calls onClick when clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const handleClick = vi.fn();
      render(<Button onClick={handleClick}>Click</Button>);

      // Act
      await user.click(screen.getByRole('button'));

      // Assert
      expect(handleClick).toHaveBeenCalledTimes(1);
    });

    it('does not call onClick when disabled', async () => {
      // Arrange
      const user = userEvent.setup();
      const handleClick = vi.fn();
      render(<Button onClick={handleClick} disabled>Disabled</Button>);

      // Act
      await user.click(screen.getByRole('button'));

      // Assert
      expect(handleClick).not.toHaveBeenCalled();
    });
  });
});
