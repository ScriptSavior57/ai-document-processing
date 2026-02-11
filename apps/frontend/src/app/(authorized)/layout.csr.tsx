import { useAuth } from "../auth-context";

export default function LayoutCSR({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();

  // If user is not authenticated, return the children directly as well
  if (!user) {
    return null; // Redirect will happen via auth context
  }

  return children;
}
