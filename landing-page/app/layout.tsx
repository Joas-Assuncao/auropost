import type { Metadata } from "next"
import { Inter, JetBrains_Mono } from "next/font/google"
import "./globals.css"

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
})

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
})

const SITE_URL = "https://auropost.com"
const TITLE = "AuroPost — A agência operada por IA."
const DESCRIPTION =
  "AuroPost é a agência de conteúdo operada por IA. Posts, e-mails e artigos prontos para publicar — pagos por entrega, sem contratar equipe."

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: TITLE,
    template: "%s | AuroPost",
  },
  description: DESCRIPTION,
  keywords: [
    "agência de conteúdo IA",
    "conteúdo com inteligência artificial",
    "posts para redes sociais",
    "produção de conteúdo automatizada",
    "agência de marketing IA",
    "conteúdo para Instagram",
    "conteúdo para LinkedIn",
    "newsletter com IA",
    "auropost",
  ],
  authors: [{ name: "AuroPost", url: SITE_URL }],
  creator: "AuroPost",
  publisher: "AuroPost",
  robots: {
    index: true,
    follow: true,
    googleBot: { index: true, follow: true, "max-image-preview": "large" },
  },
  alternates: { canonical: SITE_URL },
  openGraph: {
    type: "website",
    locale: "pt_BR",
    url: SITE_URL,
    siteName: "AuroPost",
    title: TITLE,
    description: DESCRIPTION,
    images: [
      {
        url: "/images/Logotype.png",
        width: 1200,
        alt: "AuroPost — A agência operada por IA",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: TITLE,
    description: DESCRIPTION,
    images: ["/images/Logotype.png"],
  },
}

const jsonLd = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": `${SITE_URL}/#organization`,
      name: "AuroPost",
      url: SITE_URL,
      logo: {
        "@type": "ImageObject",
        url: `${SITE_URL}/images/Logotype.png`,
      },
      description: DESCRIPTION,
      foundingLocation: { "@type": "Place", addressCountry: "BR" },
      parentOrganization: {
        "@type": "Organization",
        "@id": "https://devjasj.com.br/#organization",
        name: "DEVJASJ",
        url: "https://devjasj.com.br",
      },
    },
    {
      "@type": "WebSite",
      "@id": `${SITE_URL}/#website`,
      url: SITE_URL,
      name: "AuroPost",
      publisher: { "@id": `${SITE_URL}/#organization` },
      inLanguage: "pt-BR",
    },
  ],
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR" className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
      </head>
      <body>{children}</body>
    </html>
  )
}
