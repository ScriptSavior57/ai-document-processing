"use client";

import { Card, CardHeader, CardBody, CardFooter } from "@heroui/card";
import { Input } from "@heroui/input";
import { useState } from "react";
import { useTranslation } from "react-i18next";

import { useAuth } from "@/app/auth-context";
import { AILogo } from "@/components/icons";
import { Heading } from "@/components/common";
import { PrimaryButton } from "@/components/common/button";

export default function LoginPage() {
  const { login, loading } = useAuth();
  const { t } = useTranslation();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    login({ email, password });
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-background-white">
      <Card className="w-full max-w-md bg-background-white border border-border rounded-lg animate-slide-up">
        <form onSubmit={handleSubmit}>
          <CardHeader className="flex flex-col gap-4 items-center pt-8 pb-6 animate-fade-in">
            <Heading
              className="text-main-primary"
              icon={<AILogo />}
              title={t("login:title")}
            />

            <div className="w-full px-8">
              <h2 className="text-xl font-bold text-center text-text-black">
                {t("login:login")}
              </h2>
              <div className="mt-2 h-[3px] w-full bg-main-primary" />
            </div>
          </CardHeader>

          <CardBody className="flex flex-col gap-6 px-8 pb-8">
            <div className="flex flex-col gap-4">
              <div className="flex flex-col gap-1 animate-slide-up [animation-delay:0.1s] [animation-fill-mode:both]">
                <label className="text-body-m text-text-black">
                  {t("login:emailLabel")}
                </label>
                <Input
                  required
                  classNames={{
                    input: "text-body-s text-text-disabled",
                    inputWrapper:
                      "border border-border bg-background-white h-[48px]",
                  }}
                  placeholder={t("login:emailPlaceholder")}
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>

              <div className="flex flex-col gap-1 animate-slide-up [animation-delay:0.2s] [animation-fill-mode:both]">
                <label className="text-body-m text-text-black">
                  {t("login:passwordLabel")}
                </label>
                <Input
                  required
                  classNames={{
                    input: "text-body-s text-text-disabled",
                    inputWrapper:
                      "border border-border bg-background-white h-[48px]",
                  }}
                  placeholder={t("login:passwordPlaceholder")}
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
            </div>
            <PrimaryButton
              className="w-full animate-slide-up [animation-delay:0.3s] [animation-fill-mode:both]"
              disabled={loading}
              type="submit"
            >
              {loading ? t("login:loggingIn") : t("login:loginButton")}
            </PrimaryButton>
          </CardBody>
          <CardFooter />
        </form>
      </Card>
    </div>
  );
}
