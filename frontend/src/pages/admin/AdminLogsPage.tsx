import { useState } from "react";
import { format } from "date-fns";

import { AdminNav } from "@/components/admin/AdminNav";
import { Card, CardContent, Badge } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/form-primitives";
import { useAdminLogs } from "@/hooks/useAdmin";

const LEVELS = ["ALL", "INFO", "WARNING", "ERROR"];

const LEVEL_VARIANT: Record<string, "outline" | "destructive" | "secondary"> = {
  INFO: "outline",
  WARNING: "secondary",
  ERROR: "destructive",
};

export default function AdminLogsPage() {
  const [level, setLevel] = useState("ALL");
  const { data, isLoading } = useAdminLogs(150, level === "ALL" ? undefined : level);

  return (
    <div>
      <AdminNav />
      <div className="container py-8">
        <div className="flex items-center justify-between">
          <h1 className="font-display text-2xl font-bold">System Logs</h1>
          <Select value={level} onValueChange={setLevel}>
            <SelectTrigger className="w-40">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {LEVELS.map((l) => (
                <SelectItem key={l} value={l}>
                  {l}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <Card className="mt-6">
          <CardContent className="p-0">
            {isLoading && (
              <div className="space-y-2 p-6">
                {Array.from({ length: 8 }).map((_, i) => (
                  <Skeleton key={i} className="h-8 w-full" />
                ))}
              </div>
            )}
            {!isLoading && (!data || data.length === 0) && (
              <p className="p-6 text-center text-sm text-muted-foreground">No logs recorded yet.</p>
            )}
            <ul className="divide-y divide-border font-mono text-xs">
              {data?.map((log) => (
                <li key={log.id} className="flex items-start gap-3 p-3">
                  <Badge variant={LEVEL_VARIANT[log.level] ?? "outline"} className="mt-0.5 shrink-0">
                    {log.level}
                  </Badge>
                  <span className="shrink-0 text-muted-foreground">
                    {format(new Date(log.created_at), "MMM d HH:mm:ss")}
                  </span>
                  <span className="shrink-0 text-muted-foreground">[{log.source}]</span>
                  <span className="break-all">{log.message}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
