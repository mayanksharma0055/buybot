import { useState } from "react";
import { format } from "date-fns";

import { AdminNav } from "@/components/admin/AdminNav";
import { Card, CardContent, Badge } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/form-primitives";
import { Skeleton } from "@/components/ui/skeleton";
import { useAdminUsers, useUpdateAdminUser } from "@/hooks/useAdmin";

export default function AdminUsersPage() {
  const [page, setPage] = useState(1);
  const { data, isLoading } = useAdminUsers(page, 20);
  const updateUser = useUpdateAdminUser();

  return (
    <div>
      <AdminNav />
      <div className="container py-8">
        <h1 className="font-display text-2xl font-bold">Users</h1>
        <p className="mt-1 text-sm text-muted-foreground">{data?.total ?? 0} total registered users</p>

        <Card className="mt-6">
          <CardContent className="p-0">
            {isLoading ? (
              <div className="space-y-3 p-6">
                {Array.from({ length: 6 }).map((_, i) => (
                  <Skeleton key={i} className="h-10 w-full" />
                ))}
              </div>
            ) : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-muted-foreground">
                    <th className="p-4 font-medium">Name</th>
                    <th className="p-4 font-medium">Email</th>
                    <th className="p-4 font-medium">Joined</th>
                    <th className="p-4 font-medium">Active</th>
                    <th className="p-4 font-medium">Admin</th>
                  </tr>
                </thead>
                <tbody>
                  {data?.items.map((u) => (
                    <tr key={u.id} className="border-b border-border last:border-0">
                      <td className="p-4 font-medium">{u.full_name}</td>
                      <td className="p-4 text-muted-foreground">{u.email}</td>
                      <td className="p-4 text-muted-foreground">{format(new Date(u.created_at), "MMM d, yyyy")}</td>
                      <td className="p-4">
                        <Switch
                          checked={u.is_active}
                          onCheckedChange={(checked) => updateUser.mutate({ userId: u.id, data: { is_active: checked } })}
                        />
                      </td>
                      <td className="p-4">
                        {u.is_admin ? (
                          <Badge variant="secondary">Admin</Badge>
                        ) : (
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => updateUser.mutate({ userId: u.id, data: { is_admin: true } })}
                          >
                            Promote
                          </Button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </CardContent>
        </Card>

        {data && data.total_pages > 1 && (
          <div className="mt-4 flex items-center justify-center gap-2">
            <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
              Previous
            </Button>
            <span className="text-sm text-muted-foreground">
              Page {page} of {data.total_pages}
            </span>
            <Button variant="outline" size="sm" disabled={page >= data.total_pages} onClick={() => setPage((p) => p + 1)}>
              Next
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}
