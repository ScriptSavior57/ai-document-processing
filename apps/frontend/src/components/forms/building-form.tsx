"use client";

import { useState, useEffect, FormEvent } from "react";
import { Input } from "@heroui/input";
import { Button } from "@heroui/button";
import { Card, CardBody, CardHeader } from "@heroui/react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useTranslation } from "react-i18next";

import { buildingService } from "@/lib/services/building-service";
import { BuildingUpdateRequestType } from "@/types/building-types";

export default function BuildingForm({ id }: { id?: string }) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState<BuildingUpdateRequestType>({});
  const { t } = useTranslation("buildings");
  const { t: tCommon } = useTranslation("common");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);

    if (id) {
      // updating
      buildingService
        .updateBuilding(id, {
          name: formData.name,
        })
        .then((_res) => {
          if (_res) {
            router.push("/management/buildings");
          }
        })
        .finally(() => {
          setLoading(false);
        });
    } else {
      // creating
      buildingService
        .createBuilding({
          name: formData.name || "",
        })
        .then((_res) => {
          // if (res.success) {
          router.push("/management/buildings");
          // }
        })
        .finally(() => {
          setLoading(false);
        });
    }
  };

  useEffect(() => {
    if (id) {
      setLoading(true);
      buildingService.getBuilding(id).then((res) => {
        setFormData({
          name: res.name,
        });
        setLoading(false);
      });
    }
  }, [id]);

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold">
          {id ? t("editBuilding") : t("createBuilding")}
        </h1>
        <p className="text-default-500">
          {id
            ? t("fillDetailsToEditBuilding")
            : t("fillDetailsToCreateBuilding")}
        </p>
      </div>

      <Card>
        <CardHeader className="pb-0">
          <h2 className="text-lg font-semibold mx-auto pt-2">
            {id ? t("editBuilding") : t("createBuilding")}
          </h2>
        </CardHeader>
        <CardBody>
          <form
            className="flex flex-col gap-6 p-4 pt-0"
            onSubmit={handleSubmit}
          >
            <div className="flex flex-col gap-2">
              <label className="text-sm font-medium" htmlFor="name">
                {tCommon("name")} *
              </label>
              <Input
                isRequired
                id="name"
                name="name"
                placeholder={t("enterBuildingName")}
                value={formData.name || ""}
                variant="bordered"
                onChange={(e) =>
                  setFormData({ ...formData, name: e.target.value })
                }
              />
            </div>

            <div className="flex gap-4 justify-end mt-4">
              <Button color="primary" disabled={loading} type="submit">
                {id ? tCommon("update") : tCommon("create")}
              </Button>
              <Button as={Link} disabled={loading} href="/management/buildings">
                {tCommon("cancel")}
              </Button>
            </div>
          </form>
        </CardBody>
      </Card>
    </div>
  );
}
