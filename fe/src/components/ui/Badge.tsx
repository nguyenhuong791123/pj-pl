import clsx from "clsx";

type BadgeVariant = "default" | "success" | "warning" | "danger" | "info" | "secondary";

const variants: Record<BadgeVariant, string> = {
  default: "bg-gray-100 text-gray-700",
  success: "bg-green-100 text-green-700",
  warning: "bg-yellow-100 text-yellow-800",
  danger: "bg-red-100 text-red-700",
  info: "bg-blue-100 text-blue-700",
  secondary: "bg-indigo-100 text-indigo-700",
};

interface BadgeProps {
  children: React.ReactNode;
  variant?: BadgeVariant;
  className?: string;
}

export function Badge({ children, variant = "default", className }: BadgeProps) {
  return (
    <span className={clsx("inline-flex items-center px-2 py-0.5 rounded text-xs font-medium", variants[variant], className)}>
      {children}
    </span>
  );
}

export function statusBadge(status: string) {
  const map: Record<string, { label: string; variant: BadgeVariant }> = {
    DRAFT: { label: "下書き", variant: "default" },
    PENDING: { label: "承認待ち", variant: "warning" },
    APPROVED: { label: "承認済", variant: "success" },
    REJECTED: { label: "却下", variant: "danger" },
    COMPLETED: { label: "完了", variant: "info" },
    CANCELLED: { label: "キャンセル", variant: "secondary" },
    ACTIVE: { label: "進行中", variant: "success" },
    PLANNING: { label: "計画中", variant: "warning" },
    EMPLOYEE: { label: "社員", variant: "info" },
    BP: { label: "BP", variant: "secondary" },
    ADMIN: { label: "ADMIN", variant: "danger" },
    PM: { label: "PM", variant: "secondary" },
    MEMBER: { label: "MEMBER", variant: "default" },
  };
  const item = map[status] || { label: status, variant: "default" as BadgeVariant };
  return <Badge variant={item.variant}>{item.label}</Badge>;
}