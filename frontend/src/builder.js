export function appendSymbol(text, symbol) {
  if (symbol === "DEL") return text.slice(0, -1);
  if (symbol === "SPACE") return text + " ";
  return /^[A-Z]$/.test(symbol) ? text + symbol : text;
}
