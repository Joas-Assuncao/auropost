import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useTranslation } from "react-i18next";
import {
  usePersonas,
  useCreatePersona,
  useUpdatePersona,
  useDeletePersona,
  useAdvanceStep3,
} from "@services/persona/hooks/use-personas";
import { createPersonaSchema, type PersonaFormData } from "./schema";

export function useStep3Model(onNext: () => void) {
  const { t } = useTranslation("onboarding");
  const { data: personas = [], isLoading } = usePersonas();
  const { mutateAsync: create, isPending: isCreating } = useCreatePersona();
  const { mutateAsync: update, isPending: isUpdating } = useUpdatePersona();
  const { mutate: remove } = useDeletePersona();
  const { mutateAsync: advance, isPending: isAdvancing } = useAdvanceStep3();

  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [advanceError, setAdvanceError] = useState<string | null>(null);

  const schema = useMemo(() => createPersonaSchema((key) => t(key as never)), [t]);

  const form = useForm<PersonaFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: "",
      description: "",
      age_range: "",
      preferred_channels: [],
      pain_points: [],
    },
  });

  function openAddForm() {
    form.reset({ name: "", description: "", age_range: "", preferred_channels: [], pain_points: [] });
    setEditingId(null);
    setShowForm(true);
  }

  function openEditForm(id: string) {
    const persona = personas.find((p) => p.id === id);
    if (!persona) return;
    form.reset({
      name: persona.name,
      description: persona.description ?? "",
      age_range: persona.age_range ?? "",
      preferred_channels: persona.preferred_channels ?? [],
      pain_points: persona.pain_points ?? [],
    });
    setEditingId(id);
    setShowForm(true);
  }

  function cancelForm() {
    setShowForm(false);
    setEditingId(null);
    form.reset();
  }

  const onFormSubmit = form.handleSubmit(async (data) => {
    if (editingId) {
      await update({ id: editingId, input: data });
    } else {
      await create(data);
    }
    setShowForm(false);
    setEditingId(null);
    form.reset();
  });

  async function handleAdvance() {
    setAdvanceError(null);
    try {
      await advance();
      onNext();
    } catch {
      setAdvanceError(t("step3.noPersonasError"));
    }
  }

  return {
    personas,
    isLoading,
    showForm,
    editingId,
    form,
    onFormSubmit,
    isSubmitting: isCreating || isUpdating,
    openAddForm,
    openEditForm,
    cancelForm,
    deletePersona: remove,
    handleAdvance,
    isAdvancing,
    advanceError,
    canAdvance: personas.length >= 1,
  };
}
