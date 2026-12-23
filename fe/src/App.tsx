import { Routes, Route, Navigate } from "react-router-dom";
import { useAuthStore } from "./store/auth";
import Layout from "./components/Layout";
import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import AssignmentsPage from "./pages/AssignmentsPage";
import GanttPage from "./pages/GanttPage";
import ResourceSearchPage from "./pages/ResourceSearchPage";
import UsersPage from "./pages/UsersPage";
import ProjectsPage from "./pages/ProjectsPage";
import ClientsPage from "./pages/ClientsPage";
import DepartmentsPage from "./pages/DepartmentsPage";
import SkillsPage from "./pages/SkillsPage";
import WorkLogsPage from "./pages/WorkLogsPage";
import ReportsPage from "./pages/ReportsPage";
import AuditLogsPage from "./pages/AuditLogsPage";
import NotificationsPage from "./pages/NotificationsPage";

function RequireAuth({ children }: { children: React.ReactNode }) {
  const token = useAuthStore((s) => s.token);
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function RequireRole({ roles, children }: { roles: string[]; children: React.ReactNode }) {
  const user = useAuthStore((s) => s.user);
  if (!user || !roles.includes(user.role)) return <Navigate to="/" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="assignments" element={<AssignmentsPage />} />
        <Route path="gantt" element={<GanttPage />} />
        <Route path="resources" element={<ResourceSearchPage />} />
        <Route path="work-logs" element={<WorkLogsPage />} />
        <Route path="notifications" element={<NotificationsPage />} />
        <Route
          path="reports"
          element={
            <RequireRole roles={["ADMIN"]}>
              <ReportsPage />
            </RequireRole>
          }
        />
        <Route
          path="users"
          element={
            <RequireRole roles={["ADMIN", "PM"]}>
              <UsersPage />
            </RequireRole>
          }
        />
        <Route
          path="projects"
          element={
            <RequireRole roles={["ADMIN", "PM"]}>
              <ProjectsPage />
            </RequireRole>
          }
        />
        <Route
          path="clients"
          element={
            <RequireRole roles={["ADMIN", "PM"]}>
              <ClientsPage />
            </RequireRole>
          }
        />
        <Route
          path="departments"
          element={
            <RequireRole roles={["ADMIN"]}>
              <DepartmentsPage />
            </RequireRole>
          }
        />
        <Route
          path="skills"
          element={
            <RequireRole roles={["ADMIN"]}>
              <SkillsPage />
            </RequireRole>
          }
        />
        <Route
          path="audit-logs"
          element={
            <RequireRole roles={["ADMIN"]}>
              <AuditLogsPage />
            </RequireRole>
          }
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}