import { BookOpen } from "@phosphor-icons/react";
import { useState } from "react";

export function SymbolArt({ sign, size = 66 }) {
  const [missing, setMissing] = useState(null);
  const src =
    sign.scene === "camel"
      ? "/assets/camel-still-v1.png"
      : `/assets/events-v1/${sign.id}.webp`;
  if (missing === src)
    return <BookOpen size={size} weight="thin" aria-hidden="true" />;
  return (
    <img
      src={src}
      alt=""
      width="112"
      height="102"
      loading="lazy"
      onError={() => setMissing(src)}
    />
  );
}
