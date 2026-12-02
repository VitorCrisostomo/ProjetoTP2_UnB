import { redirect } from "next/navigation";
import { loadReport } from "@/features/administracao/data";
import { readSession } from "@/features/conta/data";
import type { Report } from "@/lib/types";

type SearchParams = Promise<{ [key: string]: string | string[] | undefined }>;

const average = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });

/** Valor textual de um parâmetro da URL ("" se ausente ou repetido). */
const param = (value: string | string[] | undefined) =>
  typeof value === "string" ? value.trim() : "";

/** Erro de preenchimento do período, verificado antes de consultar o backend. */
function periodError(inicio: string, fim: string) {
  if (!inicio || !fim) return "Informe o início e o fim do período.";
  if (fim < inicio) return "A data final deve ser igual ou posterior à data inicial.";
  return null;
}

/** Distribuição em tabela, destacando as linhas com o maior total. */
function Distribution({
  label,
  column,
  rows,
}: {
  label: string;
  column: string;
  rows: { key: number; name: string; total: number }[];
}) {
  const top = Math.max(...rows.map((row) => row.total));
  return (
    <section className="card report-distribution">
      <table aria-label={label}>
        <caption>{label}</caption>
        <thead>
          <tr>
            <th scope="col">{column}</th>
            <th scope="col">Total</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.key} className={row.total === top ? "highlight" : undefined}>
              <td>{row.name}</td>
              <td>{row.total}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

function ReportResult({ report }: { report: Report }) {
  const totals = [
    ["Usuários ativos", report.total_usuarios],
    ["Pesquisas realizadas", report.total_pesquisas],
    ["Ocorrências registradas", report.total_ocorrencias],
    [
      "Ocorrências por usuário ativo",
      average.format(
        report.total_usuarios ? report.total_ocorrencias / report.total_usuarios : 0,
      ),
    ],
  ] as const;
  const empty =
    report.total_usuarios === 0 &&
    report.total_pesquisas === 0 &&
    report.total_ocorrencias === 0;
  return (
    <section className="report" aria-label="Resultado do relatório">
      {empty && (
        <p className="state-message" role="status">
          Nenhum registro no período selecionado.
        </p>
      )}
      <dl className="report-totals">
        {totals.map(([label, value]) => (
          <div className="card" key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      {report.por_tipo.length > 0 && (
        <Distribution
          label="Ocorrências por tipo"
          column="Tipo"
          rows={report.por_tipo.map((item) => ({
            key: item.tipo_id,
            name: item.tipo,
            total: item.total,
          }))}
        />
      )}
      {report.por_regiao.length > 0 && (
        <Distribution
          label="Ocorrências por região"
          column="Região"
          rows={report.por_regiao.map((item) => ({
            key: item.regiao_id,
            name: item.regiao,
            total: item.total,
          }))}
        />
      )}
    </section>
  );
}

/**
 * Relatório administrativo (HU17): uso do sistema e distribuição das
 * ocorrências no período informado na URL (`?inicio=…&fim=…`).
 */
export default async function ReportPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const account = await readSession();
  if (!account) redirect("/login");
  if (account.papel !== "administrador")
    return (
      <main>
        <h1>Relatório</h1>
        <p className="state-message" role="alert">
          Você não tem permissão para gerar o relatório.
        </p>
      </main>
    );

  const params = await searchParams;
  const inicio = param(params.inicio);
  const fim = param(params.fim);
  const requested = "inicio" in params || "fim" in params;
  const invalid = requested ? periodError(inicio, fim) : null;
  const result = requested && !invalid ? await loadReport(inicio, fim) : null;
  const error = invalid ?? (result && "error" in result ? result.error : null);

  return (
    <main>
      <h1>Relatório</h1>
      <form className="filters report-period" method="get">
        <label>
          Início
          <input type="date" name="inicio" defaultValue={inicio} required />
        </label>
        <label>
          Fim
          <input type="date" name="fim" defaultValue={fim} required />
        </label>
        <button type="submit" className="primary">
          Gerar relatório
        </button>
      </form>
      {error && (
        <p className="state-message" role="alert">
          {error}
        </p>
      )}
      {result && "report" in result && <ReportResult report={result.report} />}
    </main>
  );
}
