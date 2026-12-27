import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Input } from '@components/input';

describe('Component: Input', () => {
  describe('rendering', () => {
    it('renders with label', () => {
      // Arrange & Act
      render(<Input id="email" label="Email" />);

      // Assert
      expect(screen.getByLabelText('Email')).toBeInTheDocument();
    });

    it('renders without label', () => {
      // Arrange & Act
      render(<Input id="email" placeholder="Email" />);

      // Assert
      expect(screen.getByPlaceholderText('Email')).toBeInTheDocument();
    });
  });

  describe('error state', () => {
    it('displays error message', () => {
      // Arrange & Act
      render(<Input id="email" label="Email" error="Invalid email" />);

      // Assert
      expect(screen.getByRole('alert')).toHaveTextContent('Invalid email');
    });

    it('sets aria-invalid when error is present', () => {
      // Arrange & Act
      render(<Input id="email" label="Email" error="Required" />);

      // Assert
      expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true');
    });
  });

  describe('password toggle', () => {
    it('shows password toggle button for password type', () => {
      // Arrange & Act
      render(<Input id="password" label="Password" type="password" />);

      // Assert
      expect(screen.getByRole('button', { name: /show password/i })).toBeInTheDocument();
    });

    it('toggles password visibility', async () => {
      // Arrange
      const user = userEvent.setup();
      render(<Input id="password" label="Password" type="password" />);
      const input = screen.getByLabelText('Password');

      // Act
      await user.click(screen.getByRole('button', { name: /show password/i }));

      // Assert
      expect(input).toHaveAttribute('type', 'text');
    });
  });
});
