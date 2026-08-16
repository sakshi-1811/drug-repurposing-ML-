import { CardStatic } from "./ui/card";

export type Kpi = { icon: React.ReactNode; label: string; value: string };

export function KpiRow({ items }: { items: Kpi[] }) {
  return (
    <div className={`grid gap-4`} style={{ gridTemplateColumns: `repeat(${items.length}, minmax(0, 1fr))` }}>
      {items.map((item, i) => (
        <CardStatic key={i} className="text-center">
          <div className="text-xl">{item.icon}</div>
          <div className="mt-1.5 text-[10.5px] font-bold uppercase tracking-wide text-slate-500">
            {item.label}
          </div>
          <div className="mt-1 font-mono text-2xl font-bold text-teal">{item.value}</div>
        </CardStatic>
      ))}
    </div>
  );
}
