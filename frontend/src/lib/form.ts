/** Valor textual de um campo do formulário ("" se ausente). */
export function field(form: FormData | null | undefined, name: string) {
  const value = form?.get(name);
  return typeof value === "string" ? value : "";
}
