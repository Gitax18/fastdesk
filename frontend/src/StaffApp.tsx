import { useEffect } from "react";

import { Layout } from "./components/Layout";
import { StaffPage } from "./pages/StaffPage";
import { useHash } from "./useHash";

/** The staff site at /staff. An open ticket is in the hash, as in /staff#/7. */
export default function StaffApp() {
  const ticketId = useHash().match(/^#\/(\d+)$/)?.[1];
  useEffect(() => {
    document.title = "FastDesk Staff";
  }, []);
  return (
    <Layout name="FastDesk Staff" width="max-w-7xl">
      <StaffPage ticketId={ticketId ? Number(ticketId) : null} />
    </Layout>
  );
}
