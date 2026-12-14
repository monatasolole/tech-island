"use client";

import { useId, type ReactNode } from "react";
import { coatColors, hairColors, shirtColors, type DoctorAppearance } from "@/config/doctorAppearance";
import { islandConfig } from "@/config/island";
import { useIslandStore } from "@/stores/useIslandStore";

const selectClasses = "min-h-10 w-[48%] min-w-0 cursor-pointer rounded-lg border border-[#a8bfb6] bg-white px-2 py-1.5 text-sm text-[#203e36] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#328d7d]";

function Field({ label, children }: { label: string; children: (id: string) => ReactNode }) {
  const id = useId();
  return <div className="flex items-center justify-between gap-3"><label htmlFor={id} className="text-sm text-[#29473f]">{label}</label>{children(id)}</div>;
}

export function DoctorCustomizationPanel() {
  const appearance = useIslandStore((state) => state.doctorAppearance);
  const update = useIslandStore((state) => state.updateDoctorAppearance);
  const reset = useIslandStore((state) => state.resetDoctorAppearance);
  const index = useIslandStore((state) => state.characterMotionIndices.doctor ?? 0);
  const setMotion = useIslandStore((state) => state.setCharacterMotion);
  const pov = useIslandStore((state) => state.characterPov);
  const isWalking = useIslandStore((state) => state.isWalking);
  const motions = islandConfig.characters.find((character) => character.id === "doctor")!.asset.motions!;

  return <aside aria-labelledby="doctor-customize-title" className="absolute inset-x-3 bottom-3 z-20 max-h-[36dvh] overflow-y-auto overscroll-contain rounded-3xl border border-white/70 bg-[#faf9f3]/95 p-5 text-[#203e36] shadow-xl backdrop-blur-md min-[901px]:inset-x-auto min-[901px]:top-[108px] min-[901px]:right-6 min-[901px]:bottom-6 min-[901px]:w-[320px] min-[901px]:max-h-none min-[901px]:p-6">
    <div className="mb-5 flex items-start justify-between gap-3">
      <div>
        <h2 id="doctor-customize-title" className="font-serif text-4xl leading-tight tracking-tight">Doctor</h2>
        <p className="mt-1 text-xs text-[#536d68]">Doctor.glb · 4 animations</p>
      </div>
      <span className="rounded-full bg-[#e5efea] px-2.5 py-1 text-xs text-[#328d7d]">{pov === "front" ? "Front" : "Back"} view</span>
    </div>

    <fieldset className="mb-6 space-y-3">
      <legend className="mb-3 w-full border-b border-[#cbd9d2] pb-2 text-sm font-semibold">Movement</legend>
      <Field label="Animation">{(id) => <select id={id} value={index} onChange={(event) => setMotion("doctor", Number(event.target.value), motions.length)} className={selectClasses}>
        {motions.map((motion, i) => <option key={motion.clip} value={i}>{motion.label}</option>)}
      </select>}</Field>
      <p role="status" className="text-xs leading-relaxed text-[#536d68]">{!isWalking ? "Paused with the island." : index === 1 ? "Standing still. Idle animation is playing." : index === 2 ? "Running at twice the walking speed." : "Moving at walking speed."}</p>
    </fieldset>

    <fieldset className="space-y-3">
      <legend className="mb-3 w-full border-b border-[#cbd9d2] pb-2 text-sm font-semibold">Appearance</legend>
      <Field label="Hairstyle">{(id) => <select id={id} value={appearance.hairstyle} onChange={(event) => update({ hairstyle: event.target.value as DoctorAppearance["hairstyle"] })} className={selectClasses}>
        <option value="side-part">Side part</option><option value="bald">Bald</option>
      </select>}</Field>
      <Field label="Hair color">{(id) => <select id={id} value={appearance.hairColor} disabled={appearance.hairstyle === "bald"} onChange={(event) => update({ hairColor: event.target.value as DoctorAppearance["hairColor"] })} className={`${selectClasses} disabled:cursor-not-allowed disabled:opacity-40`}>
        {hairColors.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
      </select>}</Field>
      <Field label="Coat color">{(id) => <select id={id} value={appearance.coatColor} onChange={(event) => update({ coatColor: event.target.value as DoctorAppearance["coatColor"] })} className={selectClasses}>
        {coatColors.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
      </select>}</Field>
      <Field label="Shirt color">{(id) => <select id={id} value={appearance.shirtColor} onChange={(event) => update({ shirtColor: event.target.value as DoctorAppearance["shirtColor"] })} className={selectClasses}>
        {shirtColors.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
      </select>}</Field>
      {([
        ["wearTie", "Wear tie"], ["wearStethoscope", "Stethoscope"], ["wearBadge", "ID badge"],
      ] as const).map(([key, label]) => <Field key={key} label={label}>{(id) => <input id={id} type="checkbox" checked={appearance[key]} onChange={(event) => update({ [key]: event.target.checked })} className="size-5 cursor-pointer accent-[#328d7d] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#328d7d]" />}</Field>)}
    </fieldset>
    <button type="button" onClick={reset} className="mt-6 w-full cursor-pointer rounded-xl border border-[#cbd9d2] px-4 py-2.5 text-sm font-semibold transition-colors hover:bg-[#e5efea] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#328d7d]">Reset appearance</button>
  </aside>;
}
