/** @type {import('tailwindcss').Config} */
// As cores estão aqui e não no CSS. O teste de contraste em catalogo/tests lê esta lista.
module.exports = {
  content: ["../catalogo/templates/**/*.html"],
  theme: {
    extend: {
      colors: {
        fundo: "#FAF7F2",
        superficie: "#FFFFFF",
        texto: "#1B2430",
        "texto-suave": "#4A5568",
        primaria: "#0E5E5C",
        "primaria-escura": "#0A4A48",
        destaque: "#8A4B0F",
        erro: "#B42318",
        fronteira: "#7A7062",
      },
    },
  },
  plugins: [],
};
