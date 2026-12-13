import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Database, Server, Users2, Package, CircleDot } from "lucide-react";

import { AdminNav } from "@/components/admin/AdminNav";
import { Card, CardContent, CardHeader, CardTitle, Badge } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useAdminDashboard } from "@/hooks/useAdmin";
import { cn } from "@/lib/utils";

const STATUS_COLOR: Record<string, string> = {
  healthy: "text-success",
  unhealthy: "text-destructive",
  unreachable: "text-destructive",
  unknown: "text-muted-foreground",
};

export default function AdminDashboardPage() {
  const { data, isLoading } = useAdminDashboard();

  return (
    <div>
      <AdminNav />
      <div className="container py-8">
        <h1 className="font-display text-2xl font-bold">Admin Dashboard</h1>

        <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard icon={Users2} label="Total users" value={data?.total_users} loading={isLoading} />
          <StatCard icon={Users2} label="Active users" value={data?.total_active_users} loading={isLoading} />
          <StatCard icon={Package} label="Products cached" value={data?.total_products} loading={isLoading} />
          <StatCard icon={CircleDot} label="Searches today" value={data?.total_searches_today} loading={isLoading} />
        </div>

        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>Searches — last 7 days</CardTitle>
            </CardHeader>
            <CardContent>
              {isLoading ? (
                <Skeleton className="h-56 w-full" />
              ) : (
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={data?.searches_last_7_days ?? []}>
                    <XAxis dataKey="date" tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" />
                    <YAxis tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" allowDecimals={false} />
                    <Tooltip
                      contentStyle={{
                        background: "hsl(var(--popover))",
                        border: "1px solid hsl(var(--border))",
                        borderRadius: 8,
                        fontSize: 12,
                      }}
                    />
                    <Bar dataKey="search_count" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Server className="h-4 w-4" /> System status
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              {isLoading && <Skeleton className="h-32 w-full" />}
              {data && (
                <>
                  <StatusRow label="Database" status={data.system_status.database_status} icon={Database} />
                  <StatusRow label="Redis" status={data.system_status.redis_status} icon={Server} />
                  <StatusRow label="Celery workers" status={data.system_status.celery_status} icon={Server} />
                  <div className="flex flex-wrap gap-1.5 pt-2">
                    {data.system_status.active_scrapers.map((s) => (
                      <Badge key={s} variant="outline">
                        {s}
                      </Badge>
                    ))}
                  </div>
                </>
              )}
            </CardContent>
          </Card>
        </div>

        <Card className="mt-6">
          <CardHeader>
            <CardTitle>Top products</CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && <Skeleton className="h-40 w-full" />}
            {data && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-muted-foreground">
                    <th className="pb-2 font-medium">Title</th>
                    <th className="pb-2 font-medium">Platform</th>
                    <th className="pb-2 font-medium">Views</th>
                    <th className="pb-2 font-medium">Wishlisted</th>
                  </tr>
                </thead>
                <tbody>
                  {data.top_products.map((p) => (
                    <tr key={p.product_id} className="border-b border-border last:border-0">
                      <td className="py-2.5 pr-4">{p.title}</td>
                      <td className="py-2.5 pr-4 capitalize">{p.platform.replace("_", " ")}</td>
                      <td className="py-2.5 pr-4">{p.view_count}</td>
                      <td className="py-2.5">{p.wishlist_count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function StatCard({
  icon: Icon,
  label,
  value,
  loading,
}: {
  icon: typeof Users2;
  label: string;
  value?: number;
  loading: boolean;
}) {
  return (
    <Card>
      <CardContent className="flex items-center gap-4 pt-6">
        <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-primary/10 text-primary">
          <Icon className="h-5 w-5" />
        </div>
        <div>
          {loading ? <Skeleton className="h-7 w-12" /> : <p className="font-display text-2xl font-bold">{value ?? 0}</p>}
          <p className="text-xs text-muted-foreground">{label}</p>
        </div>
      </CardContent>
    </Card>
  );
}

function StatusRow({ label, status, icon: Icon }: { label: string; status: string; icon: typeof Database }) {
  return (
    <div className="flex items-center justify-between">
      <span className="flex items-center gap-2 text-muted-foreground">
        <Icon className="h-4 w-4" /> {label}
      </span>
      <span className={cn("font-medium capitalize", STATUS_COLOR[status] ?? "text-muted-foreground")}>{status}</span>
    </div>
  );
}
