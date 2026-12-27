import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { LoginView } from '@pages/auth/login/view';
import { createLoginSchema, type LoginFormData } from '@pages/auth/login/schema';

function LoginViewWrapper({
  onSubmit = vi.fn(),
  onGoogleSignIn = vi.fn(),
  isLoading = false,
  isGoogleLoading = false,
  error = null,
}: {
  onSubmit?: ReturnType<typeof vi.fn>;
  onGoogleSignIn?: ReturnType<typeof vi.fn>;
  isLoading?: boolean;
  isGoogleLoading?: boolean;
  error?: string | null;
}) {
  const loginSchema = createLoginSchema((key) => key);
  const form = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: '', password: '' },
  });

  return (
    <LoginView
      form={form}
      onSubmit={onSubmit}
      onGoogleSignIn={onGoogleSignIn}
      isLoading={isLoading}
      isGoogleLoading={isGoogleLoading}
      error={error}
    />
  );
}

async function renderWithRouter(ui: React.ReactElement) {
  const rootRoute = createRootRoute({ component: () => <>{ui}</> });
  const router = createRouter({ routeTree: rootRoute, history: createMemoryHistory() });
  await router.load();
  return render(<RouterProvider router={router} />);
}

describe('Component: LoginView', () => {
  describe('rendering', () => {
    it('renders email input', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper />);

      // Assert
      expect(screen.getByLabelText('Email')).toBeInTheDocument();
    });

    it('renders password input', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper />);

      // Assert
      expect(screen.getByLabelText('Password')).toBeInTheDocument();
    });

    it('renders sign in button', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper />);

      // Assert
      expect(screen.getByRole('button', { name: 'Sign in' })).toBeInTheDocument();
    });

    it('renders Google sign in button', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper />);

      // Assert
      expect(screen.getByRole('button', { name: /continue with google/i })).toBeInTheDocument();
    });
  });

  describe('error display', () => {
    it('shows error alert when error prop is set', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper error="Invalid email or password" />);

      // Assert
      expect(screen.getByRole('alert')).toHaveTextContent('Invalid email or password');
    });

    it('does not show error alert when error is null', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper error={null} />);

      // Assert
      expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    });
  });

  describe('loading state', () => {
    it('shows loading state on sign in button when isLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper isLoading={true} />);

      // Assert
      expect(screen.getByText('Loading...')).toBeInTheDocument();
    });

    it('disables Google button when isLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper isLoading={true} />);

      // Assert
      expect(screen.getByRole('button', { name: /continue with google/i })).toBeDisabled();
    });

    it('shows loading state on Google button when isGoogleLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper isGoogleLoading={true} />);

      // Assert
      expect(screen.getByText('Loading...')).toBeInTheDocument();
    });

    it('disables sign in button when isGoogleLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<LoginViewWrapper isGoogleLoading={true} />);

      // Assert
      expect(screen.getByRole('button', { name: 'Sign in' })).toBeDisabled();
    });
  });

  describe('interactions', () => {
    it('calls onGoogleSignIn when Google button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onGoogleSignIn = vi.fn();
      await renderWithRouter(<LoginViewWrapper onGoogleSignIn={onGoogleSignIn} />);

      // Act
      await user.click(screen.getByRole('button', { name: /continue with google/i }));

      // Assert
      expect(onGoogleSignIn).toHaveBeenCalledTimes(1);
    });
  });
});
