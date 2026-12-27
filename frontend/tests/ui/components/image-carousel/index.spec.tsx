import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ImageCarousel } from '@components/image-carousel';
import type { ContentImage } from '@services/content/types';

function makeImage(overrides: Partial<ContentImage> = {}): ContentImage {
  return {
    id: crypto.randomUUID(),
    image_url: 'https://s3.example.com/img.png',
    model: 'higgsfield/seedream',
    selected: false,
    slide_index: 0,
    slide_text: null,
    ...overrides,
  };
}

describe('Component: ImageCarousel', () => {
  describe('rendering', () => {
    it('renders a slide for each image', () => {
      // Arrange
      const images = [makeImage(), makeImage(), makeImage()];

      // Act
      render(<ImageCarousel images={images} onSaveSelection={vi.fn()} />);

      // Assert
      expect(screen.getAllByRole('radio')).toHaveLength(3);
    });

    it('shows empty message when no images provided', () => {
      // Arrange & Act
      render(<ImageCarousel images={[]} onSaveSelection={vi.fn()} />);

      // Assert
      expect(screen.queryByRole('radio')).not.toBeInTheDocument();
    });

    it('pre-selects images that have selected=true', () => {
      // Arrange
      const images = [
        makeImage({ selected: true }),
        makeImage({ selected: false }),
      ];

      // Act
      render(<ImageCarousel images={images} onSaveSelection={vi.fn()} />);

      // Assert
      const radios = screen.getAllByRole('radio');
      expect(radios[0]).toBeChecked();
      expect(radios[1]).not.toBeChecked();
    });

    it('shows counter with 0 selected when none are pre-selected', () => {
      // Arrange
      const images = [makeImage(), makeImage()];

      // Act
      render(<ImageCarousel images={images} onSaveSelection={vi.fn()} />);

      // Assert
      expect(screen.getByText(/0.*2/)).toBeInTheDocument();
    });
  });

  describe('selection', () => {
    it('selects image when radio is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const images = [makeImage()];
      render(<ImageCarousel images={images} onSaveSelection={vi.fn()} />);

      const radio = screen.getByRole('radio');
      expect(radio).not.toBeChecked();

      // Act
      await user.click(radio);

      // Assert
      expect(radio).toBeChecked();
    });

    it('updates counter when images are toggled', async () => {
      // Arrange
      const user = userEvent.setup();
      const images = [makeImage(), makeImage()];
      render(<ImageCarousel images={images} onSaveSelection={vi.fn()} />);

      // Act
      const [first] = screen.getAllByRole('radio');
      await user.click(first);

      // Assert
      expect(screen.getByText(/1.*2/)).toBeInTheDocument();
    });
  });

  describe('save action', () => {
    it('calls onSaveSelection with selected image ids when save button clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const img1 = makeImage();
      const img2 = makeImage();
      const onSave = vi.fn().mockResolvedValue(undefined);
      render(<ImageCarousel images={[img1, img2]} onSaveSelection={onSave} />);

      const [first] = screen.getAllByRole('radio');
      await user.click(first);

      // Act
      await user.click(screen.getByRole('button', { name: /save/i }));

      // Assert
      expect(onSave).toHaveBeenCalledWith([img1.id]);
    });

    it('save button is disabled when there are no unsaved changes', () => {
      // Arrange
      const images = [makeImage({ selected: false })];
      render(<ImageCarousel images={images} onSaveSelection={vi.fn()} />);

      // Assert
      expect(screen.getByRole('button', { name: /save/i })).toBeDisabled();
    });

    it('save button is enabled after toggling a checkbox', async () => {
      // Arrange
      const user = userEvent.setup();
      const images = [makeImage()];
      render(<ImageCarousel images={images} onSaveSelection={vi.fn()} />);

      // Act
      await user.click(screen.getByRole('radio'));

      // Assert
      expect(screen.getByRole('button', { name: /save/i })).not.toBeDisabled();
    });
  });
});
