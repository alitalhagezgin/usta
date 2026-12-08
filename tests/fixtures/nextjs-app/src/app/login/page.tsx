import { LoginForm } from "@/components/LoginForm";

export default function LoginPage() {
  return (
    <section className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Log in</h1>
      <LoginForm />
    </section>
  );
}
