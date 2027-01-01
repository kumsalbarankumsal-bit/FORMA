/* kurulumun üst başlığı aynı zamanda sekmedir: ders kütüphanesi ile oyun pomodorosu yan yana iki oda */
import React from "react";
const L = [["ders", "Ders kütüphanesi"], ["oyun", "Oyun pomodorosu"]];
export const Sekme = ({ su, gec }) => <div className="et-sk" role="tablist" aria-label="Ders mi, oyun mu" onKeyDown={(e) => { if (e.key === "ArrowLeft" || e.key === "ArrowRight") { e.preventDefault(); gec(su === "ders" ? "oyun" : "ders"); } }}>{L.map(([id, ad]) => <button key={id} type="button" role="tab" aria-selected={su === id} tabIndex={su === id ? 0 : -1} onClick={() => su !== id && gec(id)}>{ad}</button>)}</div>;
