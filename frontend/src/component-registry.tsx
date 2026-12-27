/* eslint-disable react-refresh/only-export-components */
/**
 * component-registry.tsx
 *
 * BASE FILE — preserve structure, exports and semantics.
 * Fill every className="" and every empty cva() variant string
 * based on the visual extracted from the reference HTML.
 *
 * Stack: React 18 · shadcn/ui · Tailwind CSS · TypeScript · Radix UI · Lucide React
 */

import { cn } from "@/lib/utils"
import { cva, type VariantProps } from "class-variance-authority"
import {
  ChevronDown, ChevronRight,
  Copy,
  Menu,
  Plus,
  Star,
  X
} from "lucide-react"
import React, { useState } from "react"

// ─────────────────────────────────────────────────────────────────────────────
// 0. DESIGN TOKENS
//    Extracted from reference HTML (template.html + template-2.html).
// ─────────────────────────────────────────────────────────────────────────────

export const tokens = {
  colors: {
    // Primary palette — #b4c5ff accent, #0061ff action
    primary:          "#b4c5ff",
    primaryDark:      "#0052dc",
    primaryLight:     "#dbe1ff",
    primaryForeground:"#002a78",

    // Secondary palette — #99cdf1 (light blue)
    secondary:          "#99cdf1",
    secondaryDark:      "#00344c",
    secondaryLight:     "#c7e7ff",
    secondaryForeground:"#00344c",

    // Backgrounds — deep dark navy
    background:  "#0f141a",
    surface:     "#1c2027",
    card:        "#181c23",

    // Text
    textPrimary:   "#dfe2ec",
    textSecondary: "#c2c6d9",
    textMuted:     "#8c90a2",

    // Status
    success:     "#99cdf1",
    error:       "#ffb4ab",
    warning:     "#ffb59d",
    info:        "#b4c5ff",

    // Border / Ring
    border: "#424656",
    ring:   "#0061ff",
    accent: "#0061ff",
  },

  typography: {
    fontSans:  "Inter, sans-serif",
    fontMono:  "monospace",

    // Sizes (Tailwind class tokens)
    textXs:  "text-xs",
    textSm:  "text-sm",
    textBase:"text-base",
    textLg:  "text-lg",
    textXl:  "text-xl",
    text2xl: "text-2xl",
    text3xl: "text-3xl",
    text4xl: "text-4xl",
    text5xl: "text-5xl",
    text6xl: "text-6xl",

    // Weights
    weightNormal:    "font-normal",
    weightMedium:    "font-medium",
    weightSemibold:  "font-semibold",
    weightBold:      "font-bold",
    weightExtrabold: "font-extrabold",

    // Line heights
    leadingNone:    "leading-none",
    leadingTight:   "leading-tight",
    leadingSnug:    "leading-snug",
    leadingNormal:  "leading-normal",
    leadingRelaxed: "leading-relaxed",
    leadingLoose:   "leading-loose",

    // Letter spacing
    trackingTight:  "tracking-tight",
    trackingNormal: "tracking-normal",
    trackingWide:   "tracking-wide",
    trackingWidest: "tracking-widest",
  },

  spacing: {
    xs:   "4px",
    sm:   "8px",
    md:   "16px",
    lg:   "24px",
    xl:   "32px",
    "2xl":"48px",
    "3xl":"64px",
  },

  radii: {
    sm:   "0.25rem",
    md:   "0.5rem",
    lg:   "0.75rem",
    xl:   "1.5rem",
    full: "9999px",
  },

  shadows: {
    sm: "0 1px 2px rgba(0,0,0,0.05)",
    md: "0 4px 6px rgba(0,0,0,0.1)",
    lg: "16px 0 32px rgba(0,0,0,0.4)",
    xl: "0 20px 60px rgba(0,0,0,0.5)",
  },

  animation: {
    fast:   "150ms ease",
    base:   "200ms ease",
    slow:   "300ms ease-in-out",
  },

  gradients: {
    primary:    "bg-linear-to-r from-secondary to-primary",
    secondary:  "bg-linear-to-r from-secondary-container to-primary-container",
    background: "bg-linear-to-b from-background to-surface-container-lowest",
    decorative: "bg-linear-to-br from-primary/20 via-transparent to-secondary/10",
  },
} as const


// ─────────────────────────────────────────────────────────────────────────────
// 1. TYPOGRAPHY VARIANTS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Heading style variants.
 * @example <h1 className={headingVariants({ as: "h1" })}>Auropost</h1>
 */
export const headingVariants = cva("font-headline italic text-on-surface leading-tight", {
  variants: {
    as: {
      h1: "text-6xl",
      h2: "text-4xl",
      h3: "text-2xl",
      h4: "text-xl",
      h5: "text-lg",
      h6: "text-base",
    },
  },
  defaultVariants: { as: "h2" },
})

/**
 * Text style variants for body content.
 * @example <p className={textVariants({ size: "small", color: "muted" })}>…</p>
 */
export const textVariants = cva("font-sans", {
  variants: {
    size: {
      base:  "text-sm",
      large: "text-base",
      small: "text-xs",
    },
    weight: {
      normal:   "font-normal",
      medium:   "font-medium",
      semibold: "font-semibold",
      bold:     "font-bold",
    },
    color: {
      default:   "text-on-surface",
      secondary: "text-secondary",
      muted:     "text-on-surface-variant",
    },
  },
  defaultVariants: { size: "base", weight: "normal", color: "default" },
})

/**
 * Link style variants.
 * @example <a className={linkVariants({ variant: "muted" })}>…</a>
 */
export const linkVariants = cva("transition-colors duration-200 cursor-pointer", {
  variants: {
    variant: {
      default: "text-primary hover:text-primary/80 hover:underline underline-offset-4",
      hover:   "text-on-surface hover:text-primary",
      muted:   "text-on-surface-variant hover:text-primary",
    },
  },
  defaultVariants: { variant: "default" },
})

export const blockquoteClass = "border-l-4 border-primary/30 pl-4 italic text-on-surface-variant my-4"
export const codeInlineClass = "bg-surface-container-high px-1.5 py-0.5 rounded text-primary text-xs font-mono"
export const hrClass         = "border-outline-variant/20 my-8"
export const ulClass         = "list-disc pl-5 space-y-1 text-sm text-on-surface"
export const olClass         = "list-decimal pl-5 space-y-1 text-sm text-on-surface"


// ─────────────────────────────────────────────────────────────────────────────
// 2. BUTTON VARIANTS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Button style variants matching the Auropost design system.
 * @example <Button variant="primary" size="md">Create Content</Button>
 */
export const buttonVariants = cva(
  // base — always applied
  "inline-flex items-center justify-center font-bold transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:opacity-50 disabled:pointer-events-none select-none",
  {
    variants: {
      variant: {
        primary:     "bg-primary-container text-white rounded-lg hover:bg-inverse-primary shadow-lg shadow-primary-container/20 hover:scale-[0.98] active:scale-[0.96]",
        secondary:   "bg-surface-container-low/60 backdrop-blur-md border border-outline-variant/30 text-on-surface rounded-lg hover:bg-surface-container-high",
        outline:     "bg-transparent border-2 border-outline-variant/40 hover:border-primary/50 text-on-surface-variant rounded-lg",
        ghost:       "bg-transparent hover:bg-surface-container-highest/50 text-on-surface-variant hover:text-white rounded-lg",
        link:        "text-primary hover:underline underline-offset-4 p-0 h-auto font-bold",
        destructive: "bg-error-container/20 text-error border border-error/30 hover:bg-error/10 rounded-lg",
        gradient:    "bg-linear-to-r from-secondary to-primary text-on-primary rounded-lg hover:opacity-90 shadow-lg",
        icon:        "bg-surface-container-high text-on-surface-variant hover:text-white rounded-lg",
      },
      size: {
        sm:   "h-8 px-3 text-xs gap-1.5",
        md:   "h-10 px-4 text-sm gap-2",
        lg:   "h-12 px-6 text-base gap-2",
        xl:   "h-14 px-8 text-lg gap-3",
        icon: "h-10 w-10",
      },
    },
    defaultVariants: { variant: "primary", size: "md" },
  }
)

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  loading?: boolean
  leftIcon?: React.ReactNode
  rightIcon?: React.ReactNode
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, loading, leftIcon, rightIcon, children, ...props }, ref) => (
    <button
      ref={ref}
      className={cn(buttonVariants({ variant, size }), className)}
      disabled={loading || props.disabled}
      {...props}
    >
      {leftIcon && <span className="flex items-center shrink-0">{leftIcon}</span>}
      {loading
        ? <span className="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent" aria-hidden="true" />
        : children}
      {rightIcon && <span className="flex items-center shrink-0">{rightIcon}</span>}
    </button>
  )
)
Button.displayName = "Button"


// ─────────────────────────────────────────────────────────────────────────────
// 3. BADGE VARIANTS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Badge variants for status labels and tags.
 * @example <Badge variant="success" size="sm">Ready for Review</Badge>
 */
export const badgeVariants = cva("inline-flex items-center font-bold uppercase tracking-wider", {
  variants: {
    variant: {
      default:     "bg-primary/10 text-primary border border-primary/20",
      secondary:   "bg-secondary-container/20 text-secondary border border-secondary/20",
      outline:     "bg-transparent border border-outline-variant/40 text-on-surface-variant",
      destructive: "bg-error/10 text-error border border-error/20",
      success:     "bg-secondary/10 text-secondary border border-secondary/20",
      warning:     "bg-tertiary/10 text-tertiary border border-tertiary/20",
      info:        "bg-primary/10 text-primary border border-primary/20",
    },
    size: {
      sm: "px-2 py-0.5 text-[10px] rounded",
      md: "px-4 py-1.5 text-[0.6875rem] rounded-full",
      lg: "px-4 py-2 text-xs rounded-full",
    },
  },
  defaultVariants: { variant: "default", size: "md" },
})

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export const Badge = ({ className, variant, size, ...props }: BadgeProps) => (
  <span className={cn(badgeVariants({ variant, size }), className)} {...props} />
)


// ─────────────────────────────────────────────────────────────────────────────
// 4. CARD VARIANTS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Card container variants. "default" uses the Auropost glass morphism style.
 * @example <Card variant="interactive" padding="lg">…</Card>
 */
export const cardVariants = cva("rounded-xl", {
  variants: {
    variant: {
      default:     "bg-surface-container backdrop-blur-xl",
      elevated:    "bg-surface-container-low border border-outline-variant/10 shadow-xl shadow-black/20",
      outlined:    "bg-transparent border border-outline-variant/20",
      interactive: "bg-surface-container backdrop-blur-xl hover:scale-[1.02] transition-transform duration-300 cursor-pointer",
      flat:        "bg-surface-container",
    },
    padding: {
      none: "p-0",
      sm:   "p-4",
      md:   "p-6",
      lg:   "p-8",
    },
  },
  defaultVariants: { variant: "default", padding: "md" },
})

export interface CardProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof cardVariants> {
  header?: React.ReactNode
  footer?: React.ReactNode
}

export const Card = ({ className, variant, padding, header, footer, children, ...props }: CardProps) => (
  <div className={cn(cardVariants({ variant, padding }), className)} {...props}>
    {header && <div className="pb-4 mb-4 border-b border-outline-variant/10">{header}</div>}
    <div className="">{children}</div>
    {footer && <div className="pt-4 mt-4 border-t border-outline-variant/10">{footer}</div>}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 5. ALERT VARIANTS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Alert / notification bar variants.
 * @example <Alert variant="error" title="Aprovação pendente" dismissible>…</Alert>
 */
export const alertVariants = cva("flex items-start gap-3 p-4 rounded-lg text-sm", {
  variants: {
    variant: {
      success:     "bg-secondary/10 border-l-4 border-secondary text-on-surface",
      error:       "bg-error-container/10 border-l-4 border-error text-on-surface",
      warning:     "bg-tertiary/10 border-l-4 border-tertiary text-on-surface",
      info:        "bg-primary/10 border-l-4 border-primary text-on-surface",
      default:     "bg-surface-container border-l-4 border-outline-variant text-on-surface",
    },
  },
  defaultVariants: { variant: "default" },
})

export interface AlertProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof alertVariants> {
  icon?: React.ReactNode
  title?: string
  dismissible?: boolean
}

export const Alert = ({ className, variant, icon, title, dismissible, children, ...props }: AlertProps) => {
  const [visible, setVisible] = useState(true)
  if (!visible) return null
  return (
    <div className={cn(alertVariants({ variant }), className)} role="alert" {...props}>
      {icon && <span className="shrink-0 text-lg">{icon}</span>}
      <div className="flex-1 min-w-0">
        {title && <p className="text-xs font-bold text-on-surface mb-0.5">{title}</p>}
        <div className="text-[10px] text-on-surface-variant">{children}</div>
      </div>
      {dismissible && (
        <button
          onClick={() => setVisible(false)}
          className="shrink-0 p-1 rounded text-on-surface-variant hover:text-white transition-colors"
          aria-label="Dismiss"
        >
          <X className="h-4 w-4" />
        </button>
      )}
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 6. INPUT VARIANTS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Text input variants matching the Auropost form style.
 * @example <Input label="Campaign Title" placeholder="…" variant="default" />
 */
export const inputVariants = cva(
  "w-full bg-surface-container-low text-on-surface placeholder:text-on-surface-variant transition-all focus-visible:outline-none",
  {
    variants: {
      variant: {
        default: "border border-outline-variant/20 rounded-lg focus:ring-1 focus:ring-primary focus:border-primary",
        filled:  "border-none bg-surface-container rounded-lg focus:ring-1 focus:ring-primary",
        ghost:   "border-none rounded-full bg-surface-container-low focus:ring-1 focus:ring-primary-container",
      },
      state: {
        default:  "",
        error:    "border-error focus:ring-error focus:border-error",
        success:  "border-secondary focus:ring-secondary focus:border-secondary",
        disabled: "opacity-50 cursor-not-allowed",
      },
      inputSize: {
        sm: "py-2 px-3 text-xs",
        md: "py-3 px-4 text-sm",
        lg: "py-4 px-5 text-base",
      },
    },
    defaultVariants: { variant: "default", state: "default", inputSize: "md" },
  }
)

export const labelClass        = "block text-[0.6875rem] font-bold text-on-surface-variant uppercase tracking-wider mb-1 ml-1"
export const errorMessageClass = "mt-1 text-xs text-error ml-1"
export const helperTextClass   = "mt-1 text-xs text-on-surface-variant ml-1"

export interface InputProps
  extends React.InputHTMLAttributes<HTMLInputElement>,
    VariantProps<typeof inputVariants> {
  label?:   string
  error?:   string
  helper?:  string
  leftAddon?:  React.ReactNode
  rightAddon?: React.ReactNode
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, variant, state, inputSize, label, error, helper, leftAddon, rightAddon, ...props }, ref) => (
    <div className="space-y-1.5">
      {label && <label className={labelClass}>{label}</label>}
      <div className="relative flex items-center">
        {leftAddon  && <span className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">{leftAddon}</span>}
        <input
          ref={ref}
          className={cn(
            inputVariants({ variant, state, inputSize }),
            leftAddon  && "pl-10",
            rightAddon && "pr-10",
            className
          )}
          aria-invalid={!!error}
          {...props}
        />
        {rightAddon && <span className="absolute right-3 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">{rightAddon}</span>}
      </div>
      {error  && <p className={errorMessageClass} role="alert">{error}</p>}
      {helper && <p className={helperTextClass}>{helper}</p>}
    </div>
  )
)
Input.displayName = "Input"


// ─────────────────────────────────────────────────────────────────────────────
// 7. TEXTAREA VARIANTS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Textarea variants for multi-line inputs.
 * @example <Textarea label="Generation Prompt" rows={4} />
 */
export const textareaVariants = cva(
  "w-full bg-surface-container-low text-on-surface placeholder:text-on-surface-variant transition-all focus-visible:outline-none resize-none",
  {
    variants: {
      variant: {
        default: "border border-outline-variant/20 rounded-lg focus:ring-1 focus:ring-primary focus:border-primary",
        filled:  "border-none bg-surface-container rounded-lg focus:ring-1 focus:ring-primary",
      },
      state: {
        default: "",
        error:   "border-error focus:ring-error focus:border-error",
      },
    },
    defaultVariants: { variant: "default", state: "default" },
  }
)

export interface TextareaProps
  extends React.TextareaHTMLAttributes<HTMLTextAreaElement>,
    VariantProps<typeof textareaVariants> {
  label?: string
  error?: string
}

export const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, variant, state, label, error, ...props }, ref) => (
    <div className="space-y-1.5">
      {label && <label className={labelClass}>{label}</label>}
      <textarea
        ref={ref}
        className={cn(textareaVariants({ variant, state }), "py-3 px-4 text-sm", className)}
        {...props}
      />
      {error && <p className={errorMessageClass} role="alert">{error}</p>}
    </div>
  )
)
Textarea.displayName = "Textarea"


// ─────────────────────────────────────────────────────────────────────────────
// 8. SELECT VARIANTS
// ─────────────────────────────────────────────────────────────────────────────

export const selectClass = "w-full bg-surface-container-low border border-outline-variant/20 rounded-lg py-3 pl-4 pr-10 text-sm text-on-surface focus:ring-1 focus:ring-primary focus:border-primary appearance-none cursor-pointer focus:outline-none transition-all"

export interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label?: string
  options: { value: string; label: string }[]
  error?: string
}

export const Select = ({ className, label, options, error, ...props }: SelectProps) => (
  <div className="space-y-1.5">
    {label && <label className={labelClass}>{label}</label>}
    <div className="relative">
      <select className={cn(selectClass, className)} {...props}>
        {options.map(o => (
          <option key={o.value} value={o.value}>{o.label}</option>
        ))}
      </select>
      <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-on-surface-variant pointer-events-none" />
    </div>
    {error && <p className={errorMessageClass} role="alert">{error}</p>}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 9. CHECKBOX & RADIO
// ─────────────────────────────────────────────────────────────────────────────

export const checkboxClass         = "h-4 w-4 rounded border-outline-variant/40 bg-surface-container-low text-primary-container focus:ring-1 focus:ring-primary cursor-pointer accent-primary-container"
export const checkboxLabelClass    = "flex items-center gap-2 cursor-pointer group"
export const radioClass            = "h-4 w-4 border-outline-variant/40 bg-surface-container-low text-primary-container focus:ring-1 focus:ring-primary cursor-pointer accent-primary-container"
export const radioLabelClass       = "flex items-center gap-2 cursor-pointer group"

export interface CheckboxProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string
}

export const Checkbox = ({ className, label, id, ...props }: CheckboxProps) => (
  <label className={checkboxLabelClass} htmlFor={id}>
    <input
      id={id}
      type="checkbox"
      className={cn(checkboxClass, className)}
      {...props}
    />
    {label && <span className="text-sm text-on-surface group-hover:text-primary transition-colors">{label}</span>}
  </label>
)

export const Radio = ({ className, label, id, ...props }: CheckboxProps) => (
  <label className={radioLabelClass} htmlFor={id}>
    <input
      id={id}
      type="radio"
      className={cn(radioClass, className)}
      {...props}
    />
    {label && <span className="text-sm text-on-surface group-hover:text-primary transition-colors">{label}</span>}
  </label>
)


// ─────────────────────────────────────────────────────────────────────────────
// 10. TOGGLE (SWITCH)
// ─────────────────────────────────────────────────────────────────────────────

export const toggleTrackClass = "relative inline-flex h-6 w-11 cursor-pointer items-center rounded-full border-2 border-transparent bg-surface-container-highest transition-colors duration-200 focus-within:ring-2 focus-within:ring-primary focus-within:ring-offset-2 focus-within:ring-offset-background has-[:checked]:bg-primary-container"
export const toggleThumbClass = "pointer-events-none block h-5 w-5 translate-x-0 rounded-full bg-surface-container-high shadow-lg ring-0 transition-transform duration-200 peer-checked:translate-x-5 peer-checked:bg-white"

export interface ToggleProps {
  checked?: boolean
  onChange?: (checked: boolean) => void
  disabled?: boolean
  label?: string
}

export const Toggle = ({ checked = false, onChange, disabled, label }: ToggleProps) => (
  <label className="flex items-center gap-3 cursor-pointer">
    <input
      type="checkbox"
      className="sr-only peer"
      checked={checked}
      disabled={disabled}
      onChange={e => onChange?.(e.target.checked)}
    />
    <span
      className={cn(
        "relative inline-flex h-6 w-11 cursor-pointer items-center rounded-full border-2 border-transparent transition-colors duration-200 focus-within:ring-2 focus-within:ring-primary",
        checked ? "bg-primary-container" : "bg-surface-container-highest",
        disabled && "opacity-50 cursor-not-allowed"
      )}
    >
      <span
        className={cn(
          "pointer-events-none block h-5 w-5 rounded-full shadow-lg ring-0 transition-transform duration-200",
          checked ? "translate-x-5 bg-white" : "translate-x-0 bg-surface-container-high"
        )}
      />
    </span>
    {label && <span className="text-sm text-on-surface">{label}</span>}
  </label>
)


// ─────────────────────────────────────────────────────────────────────────────
// 11. NAVBAR
// ─────────────────────────────────────────────────────────────────────────────

export const navbarClass        = "fixed top-0 left-0 right-0 h-16 bg-background/40 backdrop-blur-md z-40 border-b border-outline-variant/10"
export const navbarInnerClass   = "h-full flex items-center justify-between px-8"
export const navbarLogoClass    = "shrink-0"
export const navbarLinksClass   = "hidden md:flex items-center gap-1"
export const navbarLinkClass    = "px-3 py-2 text-sm text-on-surface-variant font-medium hover:text-white rounded-lg transition-colors duration-200"
export const navbarLinkActiveClass = "text-primary font-bold bg-surface-container-high/50"
export const navbarCtaClass     = "flex items-center gap-4"

export interface NavbarProps {
  logo?: React.ReactNode
  links?: { label: string; href: string; active?: boolean }[]
  cta?: React.ReactNode
}

export const Navbar = ({ logo, links = [], cta }: NavbarProps) => {
  const [open, setOpen] = useState(false)
  return (
    <nav className={navbarClass} aria-label="Main navigation">
      <div className={navbarInnerClass}>
        <div className={navbarLogoClass}>{logo}</div>

        {/* Desktop links */}
        <div className={navbarLinksClass}>
          {links.map(l => (
            <a
              key={l.href}
              href={l.href}
              className={cn(navbarLinkClass, l.active && navbarLinkActiveClass)}
              aria-current={l.active ? "page" : undefined}
            >
              {l.label}
            </a>
          ))}
        </div>

        {cta && <div className={navbarCtaClass}>{cta}</div>}

        {/* Mobile hamburger */}
        <button
          className="md:hidden p-2 rounded-lg text-on-surface-variant hover:text-white hover:bg-surface-container-high transition-colors"
          onClick={() => setOpen(!open)}
          aria-label="Toggle menu"
          aria-expanded={open}
        >
          <Menu className="h-5 w-5" />
        </button>
      </div>

      {/* Mobile menu */}
      {open && (
        <div className="md:hidden absolute top-16 left-0 right-0 bg-background/95 backdrop-blur-md border-b border-outline-variant/10 py-4 px-6 flex flex-col gap-1">
          {links.map(l => (
            <a
              key={l.href}
              href={l.href}
              className={cn(navbarLinkClass, l.active && navbarLinkActiveClass)}
              aria-current={l.active ? "page" : undefined}
            >
              {l.label}
            </a>
          ))}
        </div>
      )}
    </nav>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 12. SIDEBAR
// ─────────────────────────────────────────────────────────────────────────────

export const sidebarClass        = "h-screen w-64 fixed left-0 top-0 bg-surface-container-low/60 backdrop-blur-xl shadow-[16px_0_32px_rgba(0,0,0,0.4)] flex flex-col py-8 px-4 z-50 transition-all duration-300"
export const sidebarNavClass     = "flex-1 space-y-1"
export const sidebarLinkClass    = "flex items-center gap-3 px-4 py-3 rounded-lg transition-colors duration-300 hover:bg-surface-container-high/50 text-on-surface-variant font-medium text-sm"
export const sidebarLinkActiveClass = "border-r-2 border-primary-container text-primary font-bold bg-surface-container-high/30"
export const sidebarIconClass    = "h-5 w-5 shrink-0"

export interface SidebarProps {
  links?: { label: string; href: string; icon?: React.ReactNode; active?: boolean }[]
  collapsed?: boolean
}

export const Sidebar = ({ links = [], collapsed }: SidebarProps) => (
  <aside
    className={cn(sidebarClass, collapsed && "w-16")}
    aria-label="Sidebar navigation"
  >
    <nav className={sidebarNavClass}>
      {links.map(l => (
        <a
          key={l.href}
          href={l.href}
          className={cn(sidebarLinkClass, l.active && sidebarLinkActiveClass)}
          aria-current={l.active ? "page" : undefined}
          title={collapsed ? l.label : undefined}
        >
          {l.icon && <span className={sidebarIconClass}>{l.icon}</span>}
          {!collapsed && <span className="truncate">{l.label}</span>}
        </a>
      ))}
    </nav>
  </aside>
)


// ─────────────────────────────────────────────────────────────────────────────
// 13. DROPDOWN
// ─────────────────────────────────────────────────────────────────────────────

export const dropdownTriggerClass = "flex items-center gap-2 text-sm text-on-surface font-medium px-3 py-2 rounded-lg hover:bg-surface-container-high transition-colors"
export const dropdownMenuClass    = "absolute right-0 mt-2 min-w-48 bg-surface-container-low border border-outline-variant/20 rounded-xl shadow-xl shadow-black/30 overflow-hidden z-50 py-1"
export const dropdownItemClass    = "w-full flex items-center gap-2 px-4 py-2.5 text-sm text-on-surface hover:bg-surface-container-high transition-colors text-left"
export const dropdownSeparatorClass = "border-outline-variant/10 my-1"

export interface DropdownItem {
  label: string
  icon?: React.ReactNode
  onClick?: () => void
  disabled?: boolean
  separator?: boolean
}

export interface DropdownProps {
  trigger: React.ReactNode
  items: DropdownItem[]
}

export const Dropdown = ({ trigger, items }: DropdownProps) => {
  const [open, setOpen] = useState(false)
  return (
    <div className="relative">
      <button
        className={dropdownTriggerClass}
        onClick={() => setOpen(!open)}
        aria-haspopup="true"
        aria-expanded={open}
      >
        {trigger}
      </button>
      {open && (
        <div className={dropdownMenuClass} role="menu">
          {items.map((item, i) =>
            item.separator ? (
              <hr key={i} className={dropdownSeparatorClass} />
            ) : (
              <button
                key={i}
                className={cn(dropdownItemClass, item.disabled && "opacity-50 cursor-not-allowed")}
                onClick={item.onClick}
                disabled={item.disabled}
                role="menuitem"
              >
                {item.icon && <span className="h-4 w-4 shrink-0 text-on-surface-variant">{item.icon}</span>}
                {item.label}
              </button>
            )
          )}
        </div>
      )}
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 14. MODAL / DIALOG
// ─────────────────────────────────────────────────────────────────────────────

export const modalOverlayClass   = "fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4"
export const modalContainerClass = "w-full max-w-lg bg-surface-container-low rounded-xl shadow-2xl shadow-black/40 border border-outline-variant/10"
export const modalHeaderClass    = "flex items-center justify-between p-6 border-b border-outline-variant/10"
export const modalTitleClass     = "text-lg font-bold text-on-surface"
export const modalBodyClass      = "p-6"
export const modalFooterClass    = "flex items-center justify-end gap-3 p-6 border-t border-outline-variant/10"

export interface ModalProps {
  open: boolean
  onClose: () => void
  title?: string
  children?: React.ReactNode
  footer?: React.ReactNode
}

export const Modal = ({ open, onClose, title, children, footer }: ModalProps) => {
  if (!open) return null
  return (
    <div className={modalOverlayClass} onClick={onClose} role="dialog" aria-modal="true" aria-label={title}>
      <div className={modalContainerClass} onClick={e => e.stopPropagation()}>
        <div className={modalHeaderClass}>
          {title && <h4 className={modalTitleClass}>{title}</h4>}
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-on-surface-variant hover:text-white hover:bg-surface-container-high transition-colors"
            aria-label="Close"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className={modalBodyClass}>{children}</div>
        {footer && <div className={modalFooterClass}>{footer}</div>}
      </div>
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 15. DRAWER
// ─────────────────────────────────────────────────────────────────────────────

export const drawerOverlayClass   = "fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex"
export const drawerContainerClass = "relative bg-surface-container-low h-full max-w-sm w-full shadow-2xl shadow-black/40 border-outline-variant/10 flex flex-col"
export const drawerHeaderClass    = "flex items-center justify-between p-6 border-b border-outline-variant/10 shrink-0"

export interface DrawerProps {
  open: boolean
  onClose: () => void
  title?: string
  side?: "left" | "right"
  children?: React.ReactNode
}

export const Drawer = ({ open, onClose, title, side = "right", children }: DrawerProps) => {
  if (!open) return null
  return (
    <div className={drawerOverlayClass} onClick={onClose} role="dialog" aria-modal="true">
      <div
        className={cn(drawerContainerClass, side === "left" ? "mr-auto border-r" : "ml-auto border-l")}
        onClick={e => e.stopPropagation()}
      >
        <div className={drawerHeaderClass}>
          {title && <h4 className="text-lg font-bold text-on-surface">{title}</h4>}
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-on-surface-variant hover:text-white hover:bg-surface-container-high transition-colors"
            aria-label="Close drawer"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-6">{children}</div>
      </div>
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 16. TOOLTIP
// ─────────────────────────────────────────────────────────────────────────────

export const tooltipWrapperClass = "relative inline-flex group"
export const tooltipContentClass = "absolute z-50 px-3 py-1.5 text-xs font-medium text-white bg-surface-container-highest rounded-lg shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 whitespace-nowrap pointer-events-none"

export interface TooltipProps {
  content: string
  children: React.ReactNode
  position?: "top" | "bottom" | "left" | "right"
}

export const Tooltip = ({ content, children, position = "top" }: TooltipProps) => (
  <div className={tooltipWrapperClass}>
    {children}
    <div
      className={cn(tooltipContentClass, {
        top:    "bottom-full left-1/2 -translate-x-1/2 mb-2",
        bottom: "top-full left-1/2 -translate-x-1/2 mt-2",
        left:   "right-full top-1/2 -translate-y-1/2 mr-2",
        right:  "left-full top-1/2 -translate-y-1/2 ml-2",
      }[position])}
      role="tooltip"
    >
      {content}
    </div>
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 17. TABS
// ─────────────────────────────────────────────────────────────────────────────

export const tabsListClass          = "flex border-b border-outline-variant/20 mb-4"
export const tabsTriggerClass       = "px-4 py-2.5 text-sm font-medium text-on-surface-variant hover:text-on-surface transition-colors border-b-2 border-transparent -mb-px"
export const tabsTriggerActiveClass = "text-primary border-b-2 border-primary-container"
export const tabsContentClass       = "pt-4 text-on-surface"

export interface Tab { label: string; content: React.ReactNode }

export const Tabs = ({ tabs }: { tabs: Tab[] }) => {
  const [active, setActive] = useState(0)
  return (
    <div className="w-full">
      <div className={tabsListClass} role="tablist">
        {tabs.map((t, i) => (
          <button
            key={i}
            onClick={() => setActive(i)}
            className={cn(tabsTriggerClass, i === active && tabsTriggerActiveClass)}
            role="tab"
            aria-selected={i === active}
          >
            {t.label}
          </button>
        ))}
      </div>
      <div className={tabsContentClass} role="tabpanel">{tabs[active]?.content}</div>
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 18. ACCORDION
// ─────────────────────────────────────────────────────────────────────────────

export const accordionItemClass    = "border-b border-outline-variant/10 last:border-0"
export const accordionTriggerClass = "flex w-full items-center justify-between py-4 text-sm font-medium text-on-surface hover:text-primary transition-colors text-left"
export const accordionContentClass = "pb-4 text-sm text-on-surface-variant leading-relaxed"

export interface AccordionItem { title: string; content: React.ReactNode }

export const Accordion = ({ items }: { items: AccordionItem[] }) => {
  const [open, setOpen] = useState<number | null>(null)
  return (
    <div className="w-full">
      {items.map((item, i) => (
        <div key={i} className={accordionItemClass}>
          <button
            className={accordionTriggerClass}
            onClick={() => setOpen(open === i ? null : i)}
            aria-expanded={open === i}
          >
            {item.title}
            <ChevronDown className={cn("h-4 w-4 text-on-surface-variant transition-transform duration-200 shrink-0", open === i && "rotate-180")} />
          </button>
          {open === i && <div className={accordionContentClass}>{item.content}</div>}
        </div>
      ))}
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 19. BREADCRUMB
// ─────────────────────────────────────────────────────────────────────────────

export const breadcrumbClass          = ""
export const breadcrumbListClass      = "flex items-center flex-wrap gap-1"
export const breadcrumbLinkClass      = "text-xs text-on-surface-variant hover:text-primary transition-colors font-medium"
export const breadcrumbSeparatorClass = "h-3 w-3 text-on-surface-variant"
export const breadcrumbCurrentClass   = "text-xs text-on-surface font-medium"

export interface BreadcrumbItem { label: string; href?: string }

export const Breadcrumb = ({ items }: { items: BreadcrumbItem[] }) => (
  <nav className={breadcrumbClass} aria-label="Breadcrumb">
    <ol className={breadcrumbListClass}>
      {items.map((item, i) => (
        <li key={i} className="flex items-center gap-1">
          {i > 0 && <ChevronRight className={breadcrumbSeparatorClass} aria-hidden="true" />}
          {item.href ? (
            <a href={item.href} className={breadcrumbLinkClass}>{item.label}</a>
          ) : (
            <span className={breadcrumbCurrentClass} aria-current="page">{item.label}</span>
          )}
        </li>
      ))}
    </ol>
  </nav>
)


// ─────────────────────────────────────────────────────────────────────────────
// 20. PAGINATION
// ─────────────────────────────────────────────────────────────────────────────

export const paginationClass       = "flex items-center gap-1"
export const paginationItemClass   = "h-9 min-w-9 px-3 flex items-center justify-center text-sm text-on-surface-variant hover:text-white hover:bg-surface-container-high rounded-lg transition-colors font-medium"
export const paginationActiveClass = "bg-primary-container text-white font-bold hover:bg-primary-container"

export interface PaginationProps {
  total: number
  current: number
  onChange: (page: number) => void
}

export const Pagination = ({ total, current, onChange }: PaginationProps) => (
  <nav className={paginationClass} aria-label="Pagination">
    <button
      className={cn(paginationItemClass, current === 1 && "opacity-50 cursor-not-allowed")}
      onClick={() => onChange(current - 1)}
      disabled={current === 1}
      aria-label="Previous page"
    >
      Previous
    </button>
    {Array.from({ length: total }, (_, i) => i + 1).map(p => (
      <button
        key={p}
        onClick={() => onChange(p)}
        className={cn(paginationItemClass, p === current && paginationActiveClass)}
        aria-current={p === current ? "page" : undefined}
      >
        {p}
      </button>
    ))}
    <button
      className={cn(paginationItemClass, current === total && "opacity-50 cursor-not-allowed")}
      onClick={() => onChange(current + 1)}
      disabled={current === total}
      aria-label="Next page"
    >
      Next
    </button>
  </nav>
)


// ─────────────────────────────────────────────────────────────────────────────
// 21. PROGRESS
// ─────────────────────────────────────────────────────────────────────────────

export const progressTrackClass = "h-2 w-full bg-surface-container-highest rounded-full overflow-hidden"
export const progressBarClass   = "h-full rounded-full transition-all duration-500 relative"

export interface ProgressProps {
  value: number        // 0–100
  label?: string
  variant?: "default" | "success" | "warning" | "error"
}

export const Progress = ({ value, label, variant = "default" }: ProgressProps) => (
  <div className="space-y-2">
    {label && <span className="text-xs font-bold uppercase tracking-widest text-on-surface-variant">{label}</span>}
    <div
      className={progressTrackClass}
      role="progressbar"
      aria-valuenow={value}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-label={label}
    >
      <div
        className={cn(progressBarClass, {
          default: "bg-linear-to-r from-secondary to-primary",
          success: "bg-secondary",
          warning: "bg-tertiary",
          error:   "bg-error",
        }[variant])}
        style={{ width: `${value}%` }}
      />
    </div>
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 22. SPINNER
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Loading spinner with size and color variants.
 * @example <Spinner size="lg" color="primary" />
 */
export const spinnerVariants = cva("animate-spin rounded-full border-current border-t-transparent", {
  variants: {
    size:  { sm: "h-4 w-4 border-2", md: "h-6 w-6 border-2", lg: "h-8 w-8 border-[3px]" },
    color: { default: "text-on-surface-variant", primary: "text-primary", white: "text-white" },
  },
  defaultVariants: { size: "md", color: "default" },
})

export interface SpinnerProps extends VariantProps<typeof spinnerVariants> {
  className?: string
}

export const Spinner = ({ className, size, color }: SpinnerProps) => (
  <div className={cn(spinnerVariants({ size, color }), className)} role="status" aria-label="Loading" />
)


// ─────────────────────────────────────────────────────────────────────────────
// 23. SKELETON
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Skeleton loading placeholder with shape variants.
 * @example <Skeleton shape="circle" width="40px" height="40px" />
 */
export const skeletonVariants = cva("animate-pulse bg-surface-container-highest", {
  variants: {
    shape: {
      line:   "rounded h-4",
      circle: "rounded-full",
      rect:   "rounded-xl",
    },
  },
  defaultVariants: { shape: "line" },
})

export interface SkeletonProps extends VariantProps<typeof skeletonVariants> {
  className?: string
  width?: string
  height?: string
}

export const Skeleton = ({ className, shape, width, height }: SkeletonProps) => (
  <div
    className={cn(skeletonVariants({ shape }), className)}
    style={{ width, height }}
    aria-hidden="true"
  />
)


// ─────────────────────────────────────────────────────────────────────────────
// 24. AVATAR
// ─────────────────────────────────────────────────────────────────────────────

export const avatarWrapperClass  = "relative inline-flex shrink-0"
export const avatarImageClass    = "w-full h-full object-cover rounded-full"
export const avatarFallbackClass = "flex items-center justify-center w-full h-full rounded-full bg-primary-container text-white font-bold uppercase text-sm"
export const avatarStatusClass   = "absolute bottom-0 right-0 h-2.5 w-2.5 rounded-full border-2 border-surface"

export interface AvatarProps {
  src?: string
  alt?: string
  fallback?: string
  size?: "sm" | "md" | "lg" | "xl"
  status?: "online" | "offline" | "busy" | "away"
}

export const Avatar = ({ src, alt = "", fallback, size = "md", status }: AvatarProps) => (
  <div className={cn(avatarWrapperClass, {
    sm: "h-8 w-8",
    md: "h-10 w-10",
    lg: "h-14 w-14",
    xl: "h-20 w-20",
  }[size])}>
    {src ? (
      <img src={src} alt={alt} className={avatarImageClass} />
    ) : (
      <span className={avatarFallbackClass} aria-label={alt}>{fallback}</span>
    )}
    {status && (
      <span className={cn(avatarStatusClass, {
        online:  "bg-secondary",
        offline: "bg-surface-container-high",
        busy:    "bg-error",
        away:    "bg-tertiary",
      }[status])} aria-label={`Status: ${status}`} />
    )}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 25. TOAST
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Toast notification variants.
 * @example <Toast variant="success" message="Content approved!" />
 */
export const toastVariants = cva("flex items-center gap-3 px-4 py-3 rounded-xl shadow-2xl shadow-black/30 border backdrop-blur-md min-w-72 max-w-sm", {
  variants: {
    variant: {
      default: "bg-surface-container-low border-outline-variant/20 text-on-surface",
      success: "bg-secondary/10 border-secondary/20 text-on-surface",
      error:   "bg-error/10 border-error/20 text-on-surface",
      warning: "bg-tertiary/10 border-tertiary/20 text-on-surface",
      info:    "bg-primary/10 border-primary/20 text-on-surface",
    },
  },
  defaultVariants: { variant: "default" },
})

export interface ToastProps extends VariantProps<typeof toastVariants> {
  message: string
  description?: string
  onClose?: () => void
  className?: string
}

export const Toast = ({ message, description, variant, onClose, className }: ToastProps) => (
  <div className={cn(toastVariants({ variant }), className)} role="status" aria-live="polite">
    <div className="flex-1 min-w-0">
      <p className="text-sm font-bold text-on-surface">{message}</p>
      {description && <p className="text-xs text-on-surface-variant mt-0.5">{description}</p>}
    </div>
    {onClose && (
      <button
        onClick={onClose}
        className="shrink-0 p-1 rounded text-on-surface-variant hover:text-white transition-colors"
        aria-label="Close notification"
      >
        <X className="h-4 w-4" />
      </button>
    )}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 26. RATING
// ─────────────────────────────────────────────────────────────────────────────

export const ratingStarClass       = "h-5 w-5 text-outline-variant cursor-pointer transition-colors hover:text-tertiary"
export const ratingStarActiveClass = "text-tertiary"

export interface RatingProps {
  value: number
  max?: number
  onChange?: (v: number) => void
  readonly?: boolean
}

export const Rating = ({ value, max = 5, onChange, readonly }: RatingProps) => (
  <div className="flex items-center gap-1" aria-label={`Rating: ${value} of ${max}`}>
    {Array.from({ length: max }).map((_, i) => (
      <Star
        key={i}
        className={cn(ratingStarClass, i < value && ratingStarActiveClass, readonly && "cursor-default")}
        onClick={() => !readonly && onChange?.(i + 1)}
        aria-hidden="true"
      />
    ))}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 27. STEPPER
// ─────────────────────────────────────────────────────────────────────────────

export const stepperWrapperClass   = "flex items-start"
export const stepCircleClass       = "w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold border-2 border-outline-variant/30 bg-surface-container text-on-surface-variant shrink-0"
export const stepCircleActiveClass = "border-primary-container bg-primary-container text-white"
export const stepCircleDoneClass   = "border-secondary bg-secondary text-on-secondary"
export const stepLabelClass        = "mt-2 text-xs text-on-surface-variant text-center max-w-16"
export const stepConnectorClass    = "flex-1 h-0.5 bg-outline-variant/20 mt-4 mx-2"

export interface Step { label: string }

export const Stepper = ({ steps, current }: { steps: Step[]; current: number }) => (
  <div className={stepperWrapperClass} aria-label="Progress steps">
    {steps.map((step, i) => (
      <React.Fragment key={i}>
        <div className="flex flex-col items-center">
          <div className={cn(
            stepCircleClass,
            i < current  && stepCircleDoneClass,
            i === current && stepCircleActiveClass,
          )}
            aria-current={i === current ? "step" : undefined}
          >
            {i < current ? "✓" : i + 1}
          </div>
          <p className={stepLabelClass}>{step.label}</p>
        </div>
        {i < steps.length - 1 && <div className={stepConnectorClass} aria-hidden="true" />}
      </React.Fragment>
    ))}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 28. TIMELINE
// ─────────────────────────────────────────────────────────────────────────────

export const timelineWrapperClass = "relative space-y-8 before:absolute before:left-[11px] before:top-2 before:bottom-2 before:w-px before:bg-outline-variant before:opacity-20"
export const timelineItemClass    = "relative flex items-start gap-8"
export const timelineDotClass     = "relative z-10 w-6 h-6 rounded-full bg-surface-container-low border-2 border-primary-container flex items-center justify-center shrink-0"
export const timelineLineClass    = ""
export const timelineTitleClass   = "text-sm font-bold text-on-surface"
export const timelineBodyClass    = "text-xs text-on-surface-variant italic mt-1"

export interface TimelineItem { title: string; body: string; date?: string }

export const Timeline = ({ items }: { items: TimelineItem[] }) => (
  <div className={timelineWrapperClass}>
    {items.map((item, i) => (
      <div key={i} className={timelineItemClass}>
        <div className="">
          <div className={timelineDotClass} aria-hidden="true" />
        </div>
        <div className="flex-1">
          <h4 className={timelineTitleClass}>{item.title}</h4>
          <p className={timelineBodyClass}>{item.body}</p>
          {item.date && <p className="text-[10px] text-on-surface-variant mt-1">{item.date}</p>}
        </div>
      </div>
    ))}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 29. TABLE
// ─────────────────────────────────────────────────────────────────────────────

export const tableWrapperClass  = "w-full overflow-x-auto rounded-xl border border-outline-variant/10"
export const tableClass         = "w-full text-sm"
export const tableHeadClass     = "border-b border-outline-variant/10"
export const tableBodyClass     = "divide-y divide-outline-variant/10"
export const tableRowClass      = "transition-colors"
export const tableRowHoverClass = "hover:bg-surface-container-high"
export const tableThClass       = "px-4 py-3 text-left text-[0.6875rem] font-bold uppercase tracking-wider text-on-surface-variant bg-surface-container-low"
export const tableTdClass       = "px-4 py-3 text-sm text-on-surface"

export interface TableColumn<T> { header: string; accessor: keyof T; render?: (v: T) => React.ReactNode }

export function DataTable<T extends Record<string, unknown>>({
  columns,
  rows,
}: {
  columns: TableColumn<T>[]
  rows: T[]
}) {
  return (
    <div className={tableWrapperClass}>
      <table className={tableClass}>
        <thead className={tableHeadClass}>
          <tr className={tableRowClass}>
            {columns.map(c => <th key={String(c.accessor)} className={tableThClass} scope="col">{c.header}</th>)}
          </tr>
        </thead>
        <tbody className={tableBodyClass}>
          {rows.map((row, i) => (
            <tr key={i} className={cn(tableRowClass, tableRowHoverClass)}>
              {columns.map(c => (
                <td key={String(c.accessor)} className={tableTdClass}>
                  {c.render ? c.render(row) : String(row[c.accessor])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 30. KBD (Keyboard Key)
// ─────────────────────────────────────────────────────────────────────────────

export const kbdClass = "inline-flex items-center px-2 py-1 text-xs font-mono font-bold text-on-surface bg-surface-container border border-outline-variant/30 rounded shadow-sm"

export const Kbd = ({ children }: { children: React.ReactNode }) => (
  <kbd className={kbdClass}>{children}</kbd>
)


// ─────────────────────────────────────────────────────────────────────────────
// 31. CHAT BUBBLE
// ─────────────────────────────────────────────────────────────────────────────

export const chatWrapperClass        = "space-y-4 p-4"
export const chatBubbleSentClass     = "max-w-xs px-4 py-2.5 rounded-2xl rounded-br-sm text-sm bg-primary-container text-white ml-auto"
export const chatBubbleReceivedClass = "max-w-xs px-4 py-2.5 rounded-2xl rounded-bl-sm text-sm bg-surface-container text-on-surface"

export interface ChatMessage { text: string; sent: boolean }

export const ChatBubble = ({ messages }: { messages: ChatMessage[] }) => (
  <div className={chatWrapperClass}>
    {messages.map((m, i) => (
      <div key={i} className={cn("flex", m.sent ? "justify-end" : "justify-start")}>
        <p className={m.sent ? chatBubbleSentClass : chatBubbleReceivedClass}>{m.text}</p>
      </div>
    ))}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 32. JUMBOTRON / HERO
// ─────────────────────────────────────────────────────────────────────────────

export const heroClass         = "py-24 px-8 text-center relative overflow-hidden bg-background"
export const heroTitleClass    = "font-headline italic text-5xl md:text-6xl text-on-surface mb-6 leading-tight"
export const heroSubtitleClass = "text-lg text-on-surface-variant max-w-2xl mx-auto mb-8 leading-relaxed"
export const heroActionsClass  = "flex items-center justify-center gap-4 flex-wrap"

export interface HeroProps {
  title:    string
  subtitle?: string
  actions?: React.ReactNode
  background?: string
}

export const Hero = ({ title, subtitle, actions, background }: HeroProps) => (
  <section className={cn(heroClass, background)}>
    <h1 className={heroTitleClass}>{title}</h1>
    {subtitle && <p className={heroSubtitleClass}>{subtitle}</p>}
    {actions && <div className={heroActionsClass}>{actions}</div>}
  </section>
)


// ─────────────────────────────────────────────────────────────────────────────
// 33. MEGA MENU
// ─────────────────────────────────────────────────────────────────────────────

export const megaMenuWrapperClass = "absolute top-full left-0 right-0 bg-surface-container-low border-b border-outline-variant/10 shadow-2xl shadow-black/30 z-50 p-8 grid grid-cols-2 md:grid-cols-4 gap-8"
export const megaMenuGroupClass   = "space-y-3"
export const megaMenuTitleClass   = "text-[0.6875rem] font-bold uppercase tracking-widest text-on-surface-variant mb-4"
export const megaMenuListClass    = "space-y-2"
export const megaMenuItemClass    = "block text-sm text-on-surface-variant hover:text-primary transition-colors"

export interface MegaMenuGroup { title: string; items: { label: string; href: string }[] }

export const MegaMenu = ({ groups }: { groups: MegaMenuGroup[] }) => (
  <div className={megaMenuWrapperClass}>
    {groups.map((g, i) => (
      <div key={i} className={megaMenuGroupClass}>
        <h4 className={megaMenuTitleClass}>{g.title}</h4>
        <ul className={megaMenuListClass}>
          {g.items.map((item, j) => (
            <li key={j}><a href={item.href} className={megaMenuItemClass}>{item.label}</a></li>
          ))}
        </ul>
      </div>
    ))}
  </div>
)


// ─────────────────────────────────────────────────────────────────────────────
// 34. BOTTOM NAVIGATION
// ─────────────────────────────────────────────────────────────────────────────

export const bottomNavClass            = "fixed bottom-0 left-0 right-0 h-16 bg-surface-container-low/80 backdrop-blur-xl border-t border-outline-variant/10 flex items-center justify-around z-40"
export const bottomNavItemClass        = "flex flex-col items-center gap-1 px-3 py-2 text-on-surface-variant hover:text-primary transition-colors"
export const bottomNavItemActiveClass  = "text-primary"

export interface BottomNavItem { label: string; href: string; icon: React.ReactNode; active?: boolean }

export const BottomNav = ({ items }: { items: BottomNavItem[] }) => (
  <nav className={bottomNavClass} aria-label="Bottom navigation">
    {items.map((item, i) => (
      <a
        key={i}
        href={item.href}
        className={cn(bottomNavItemClass, item.active && bottomNavItemActiveClass)}
        aria-current={item.active ? "page" : undefined}
      >
        {item.icon}
        <span className="text-[10px] font-medium">{item.label}</span>
      </a>
    ))}
  </nav>
)


// ─────────────────────────────────────────────────────────────────────────────
// 35. LIST GROUP
// ─────────────────────────────────────────────────────────────────────────────

export const listGroupClass           = "rounded-xl overflow-hidden border border-outline-variant/10"
export const listGroupItemClass       = "flex items-center px-4 py-3 text-sm text-on-surface hover:bg-surface-container-high transition-colors border-b border-outline-variant/10 last:border-0 cursor-pointer"
export const listGroupItemActiveClass = "bg-primary/10 text-primary font-bold"

export interface ListGroupItem { label: string; active?: boolean; onClick?: () => void }

export const ListGroup = ({ items }: { items: ListGroupItem[] }) => (
  <ul className={listGroupClass} role="list">
    {items.map((item, i) => (
      <li
        key={i}
        className={cn(listGroupItemClass, item.active && listGroupItemActiveClass)}
        onClick={item.onClick}
        role={item.onClick ? "button" : undefined}
        tabIndex={item.onClick ? 0 : undefined}
        aria-current={item.active ? "true" : undefined}
      >
        {item.label}
      </li>
    ))}
  </ul>
)


// ─────────────────────────────────────────────────────────────────────────────
// 36. CLIPBOARD INPUT
// ─────────────────────────────────────────────────────────────────────────────

export const clipboardWrapperClass = "flex items-center gap-2 bg-surface-container-low border border-outline-variant/20 rounded-lg px-3 py-2"
export const clipboardInputClass   = "flex-1 bg-transparent text-sm text-on-surface font-mono focus:outline-none"
export const clipboardButtonClass  = "shrink-0 p-1.5 rounded text-on-surface-variant hover:text-white hover:bg-surface-container-high transition-colors"

export const ClipboardInput = ({ value }: { value: string }) => {
  const [copied, setCopied] = useState(false)
  const copy = () => {
    navigator.clipboard.writeText(value)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }
  return (
    <div className={clipboardWrapperClass}>
      <input type="text" readOnly value={value} className={clipboardInputClass} aria-label="Copy value" />
      <button onClick={copy} className={clipboardButtonClass} aria-label={copied ? "Copied!" : "Copy to clipboard"}>
        <Copy className="h-4 w-4" />
      </button>
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 37. SPEED DIAL
// ─────────────────────────────────────────────────────────────────────────────

export const speedDialTriggerClass = "h-12 w-12 rounded-full bg-primary-container text-white shadow-lg shadow-primary-container/30 flex items-center justify-center transition-all duration-200 hover:scale-105 active:scale-95"
export const speedDialMenuClass    = "absolute bottom-14 right-0 flex flex-col items-end gap-3"
export const speedDialItemClass    = "flex items-center justify-center h-10 w-10 rounded-full bg-surface-container-low border border-outline-variant/20 text-on-surface shadow-lg hover:bg-surface-container-high transition-colors"

export interface SpeedDialAction { icon: React.ReactNode; label: string; onClick?: () => void }

export const SpeedDial = ({ actions }: { actions: SpeedDialAction[] }) => {
  const [open, setOpen] = useState(false)
  return (
    <div className="relative">
      <button
        className={speedDialTriggerClass}
        onClick={() => setOpen(!open)}
        aria-label="Speed dial"
        aria-expanded={open}
        aria-haspopup="true"
      >
        <Plus className={cn("h-5 w-5 transition-transform duration-200", open && "rotate-45")} />
      </button>
      {open && (
        <div className={speedDialMenuClass} role="menu">
          {actions.map((a, i) => (
            <button
              key={i}
              className={speedDialItemClass}
              onClick={a.onClick}
              title={a.label}
              role="menuitem"
              aria-label={a.label}
            >
              {a.icon}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}


// ─────────────────────────────────────────────────────────────────────────────
// 38. FLOATING LABEL INPUT
// ─────────────────────────────────────────────────────────────────────────────

export const floatingLabelWrapperClass = "relative"
export const floatingLabelInputClass   = "peer w-full bg-surface-container-low border border-outline-variant/20 rounded-lg px-4 pt-6 pb-2 text-sm text-on-surface focus:ring-1 focus:ring-primary focus:border-primary focus:outline-none placeholder-transparent transition-all"
export const floatingLabelTextClass    = "absolute left-4 top-4 text-on-surface-variant text-sm transition-all duration-150 pointer-events-none peer-placeholder-shown:top-4 peer-placeholder-shown:text-sm peer-placeholder-shown:text-on-surface-variant peer-focus:top-1.5 peer-focus:text-[10px] peer-focus:text-primary peer-focus:font-bold peer-focus:uppercase peer-focus:tracking-wider"

export const FloatingLabelInput = React.forwardRef<
  HTMLInputElement,
  React.InputHTMLAttributes<HTMLInputElement> & { label: string }
>(({ label, className, id, ...props }, ref) => (
  <div className={floatingLabelWrapperClass}>
    <input
      ref={ref}
      id={id}
      className={cn(floatingLabelInputClass, className)}
      placeholder=" "
      {...props}
    />
    <label htmlFor={id} className={floatingLabelTextClass}>{label}</label>
  </div>
))
FloatingLabelInput.displayName = "FloatingLabelInput"


// ─────────────────────────────────────────────────────────────────────────────
// 39. LAYOUT PRIMITIVES
// ─────────────────────────────────────────────────────────────────────────────

export const containerClass = "w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8"
export const sectionClass   = "py-16 md:py-24"

export const gridVariants = cva("grid", {
  variants: {
    cols: {
      1:  "grid-cols-1",
      2:  "grid-cols-1 md:grid-cols-2",
      3:  "grid-cols-1 md:grid-cols-2 lg:grid-cols-3",
      4:  "grid-cols-1 md:grid-cols-2 lg:grid-cols-4",
      6:  "grid-cols-2 md:grid-cols-3 lg:grid-cols-6",
      12: "grid-cols-12",
    },
    gap: {
      sm: "gap-4",
      md: "gap-6",
      lg: "gap-8",
    },
  },
  defaultVariants: { cols: 1, gap: "md" },
})

export const flexVariants = cva("flex", {
  variants: {
    direction: {
      row:           "flex-row",
      col:           "flex-col",
      "row-reverse": "flex-row-reverse",
      "col-reverse": "flex-col-reverse",
    },
    align: {
      start:   "items-start",
      center:  "items-center",
      end:     "items-end",
      stretch: "items-stretch",
    },
    justify: {
      start:   "justify-start",
      center:  "justify-center",
      end:     "justify-end",
      between: "justify-between",
      around:  "justify-around",
      evenly:  "justify-evenly",
    },
    wrap: {
      wrap:   "flex-wrap",
      nowrap: "flex-nowrap",
    },
    gap: {
      sm: "gap-2",
      md: "gap-4",
      lg: "gap-6",
    },
  },
  defaultVariants: { direction: "row", align: "start", justify: "start", wrap: "nowrap", gap: "md" },
})


// ─────────────────────────────────────────────────────────────────────────────
// 40. FOOTER
// ─────────────────────────────────────────────────────────────────────────────

export const footerClass        = "bg-surface-container-low/60 backdrop-blur-md border-t border-outline-variant/10 pt-16 pb-8 px-8"
export const footerSectionClass = ""
export const footerTitleClass   = "text-xs font-bold uppercase tracking-widest text-on-surface-variant mb-6"
export const footerListClass    = "space-y-3"
export const footerLinkClass    = "text-sm text-on-surface-variant hover:text-primary transition-colors font-medium"
export const footerBottomClass  = "mt-16 pt-8 border-t border-outline-variant/10 flex justify-between items-center"
export const footerCopyClass    = "text-xs text-on-surface-variant"

export interface FooterSection { title: string; links: { label: string; href: string }[] }

export const Footer = ({
  sections,
  copyright,
}: {
  sections: FooterSection[]
  copyright?: string
}) => (
  <footer className={footerClass}>
    <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
      {sections.map((s, i) => (
        <div key={i} className={footerSectionClass}>
          <h4 className={footerTitleClass}>{s.title}</h4>
          <ul className={footerListClass}>
            {s.links.map((l, j) => (
              <li key={j}><a href={l.href} className={footerLinkClass}>{l.label}</a></li>
            ))}
          </ul>
        </div>
      ))}
    </div>
    <div className={footerBottomClass}>
      <p className={footerCopyClass}>{copyright}</p>
    </div>
  </footer>
)


// ─────────────────────────────────────────────────────────────────────────────
// REGISTRY — central export map
// Preserve this object. Add new entries; never remove or rename existing keys.
// ─────────────────────────────────────────────────────────────────────────────

export const componentRegistry = {
  // Primitives
  button:             { component: Button,           variants: buttonVariants },
  badge:              { component: Badge,            variants: badgeVariants  },
  spinner:            { component: Spinner,          variants: spinnerVariants},
  skeleton:           { component: Skeleton,         variants: skeletonVariants },
  kbd:                { component: Kbd,              variants: null },

  // Feedback
  alert:              { component: Alert,            variants: alertVariants  },
  toast:              { component: Toast,            variants: toastVariants  },
  progress:           { component: Progress,         variants: null           },

  // Data entry
  input:              { component: Input,            variants: inputVariants  },
  textarea:           { component: Textarea,         variants: textareaVariants },
  select:             { component: Select,           variants: null           },
  checkbox:           { component: Checkbox,         variants: null           },
  radio:              { component: Radio,            variants: null           },
  toggle:             { component: Toggle,           variants: null           },
  floatingLabelInput: { component: FloatingLabelInput, variants: null         },
  clipboardInput:     { component: ClipboardInput,  variants: null           },

  // Display
  card:               { component: Card,             variants: cardVariants   },
  avatar:             { component: Avatar,           variants: null           },
  rating:             { component: Rating,           variants: null           },
  timeline:           { component: Timeline,         variants: null           },
  stepper:            { component: Stepper,          variants: null           },
  chatBubble:         { component: ChatBubble,       variants: null           },

  // Navigation
  navbar:             { component: Navbar,           variants: null           },
  sidebar:            { component: Sidebar,          variants: null           },
  breadcrumb:         { component: Breadcrumb,       variants: null           },
  pagination:         { component: Pagination,       variants: null           },
  tabs:               { component: Tabs,             variants: null           },
  bottomNav:          { component: BottomNav,        variants: null           },
  megaMenu:           { component: MegaMenu,         variants: null           },
  speedDial:          { component: SpeedDial,        variants: null           },

  // Overlay
  dropdown:           { component: Dropdown,         variants: null           },
  modal:              { component: Modal,            variants: null           },
  drawer:             { component: Drawer,           variants: null           },
  tooltip:            { component: Tooltip,          variants: null           },
  accordion:          { component: Accordion,        variants: null           },

  // Data
  dataTable:          { component: DataTable,        variants: null           },

  // Layout
  hero:               { component: Hero,             variants: null           },
  footer:             { component: Footer,           variants: null           },
  listGroup:          { component: ListGroup,        variants: null           },
} as const

export type ComponentName = keyof typeof componentRegistry
