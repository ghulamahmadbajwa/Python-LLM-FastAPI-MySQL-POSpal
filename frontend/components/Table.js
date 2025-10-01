import { useReactTable, getCoreRowModel } from "@tanstack/react-table";

export default function Table({ data }) {
  try {
    console.log("Table data:", data); // Debug
    if (!data || !Array.isArray(data) || data.length === 0) {
      return <p className="text-gray-500 text-sm">No data to display.</p>;
    }

    const columns = Object.keys(data[0]).map((key) => ({
      header: key.charAt(0).toUpperCase() + key.slice(1).replace(/_/g, " "),
      accessorKey: key,
    }));

    const table = useReactTable({
      data,
      columns,
      getCoreRowModel: getCoreRowModel(),
    });

    return (
      <div className="overflow-x-auto max-h-48 mt-2 rounded-lg border border-gray-200">
        <table className="min-w-full bg-white">
          <thead className="bg-gray-50 sticky top-0">
            {table.getHeaderGroups().map((headerGroup) => (
              <tr key={headerGroup.id}>
                {headerGroup.headers.map((header) => (
                  <th
                    key={header.id}
                    className="px-3 py-1 text-left text-xs font-semibold text-gray-800 border-b"
                  >
                    {header.column.columnDef.header}
                  </th>
                ))}
              </tr>
            ))}
          </thead>
          <tbody>
            {table.getRowModel().rows.map((row) => (
              <tr key={row.id} className="border-b hover:bg-gray-50">
                {row.getVisibleCells().map((cell) => (
                  <td key={cell.id} className="px-3 py-1 text-xs text-gray-700">
                    {cell.getValue() ?? "N/A"}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  } catch (err) {
    console.error("Table error:", err);
    return <p className="text-red-500 text-sm">Error rendering table: {err.message}</p>;
  }
}