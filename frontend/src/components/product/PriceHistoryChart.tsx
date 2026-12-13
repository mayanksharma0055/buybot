import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { format } from "date-fns";
import { formatCurrency } from "@/lib/utils";

interface PriceHistoryChartProps {
  data: { price: number; recorded_at: string }[];
}

export function PriceHistoryChart({ data }: PriceHistoryChartProps) {
  if (data.length < 2) {
    return (
      <p className="text-sm text-muted-foreground">
        Not enough price history yet — check back after we've tracked this product for a while.
      </p>
    );
  }

  const chartData = data.map((d) => ({ ...d, label: format(new Date(d.recorded_at), "MMM d") }));

  return (
    <ResponsiveContainer width="100%" height={220}>
      <LineChart data={chartData} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <XAxis dataKey="label" tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" />
        <YAxis
          tick={{ fontSize: 11 }}
          stroke="hsl(var(--muted-foreground))"
          tickFormatter={(v) => formatCurrency(v)}
          width={70}
        />
        <Tooltip
          formatter={(value: number) => [formatCurrency(value), "Price"]}
          contentStyle={{
            background: "hsl(var(--popover))",
            border: "1px solid hsl(var(--border))",
            borderRadius: 8,
            fontSize: 12,
          }}
        />
        <Line
          type="monotone"
          dataKey="price"
          stroke="hsl(var(--primary))"
          strokeWidth={2}
          dot={{ r: 3 }}
          activeDot={{ r: 5 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
