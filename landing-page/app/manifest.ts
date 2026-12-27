import type { MetadataRoute } from "next"

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "AuroPost",
    short_name: "AuroPost",
    description: "A agência de conteúdo operada por IA.",
    start_url: "/",
    display: "standalone",
    background_color: "#0a0a0a",
    theme_color: "#0a0a0a",
    icons: [
      {
        src: "/images/Icon.png",
        sizes: "any",
        type: "image/png",
      },
    ],
  }
}
