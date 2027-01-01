import type { ReactNode } from "react";
import { DEMO, RUN_URL } from "../lib/demo";
import { Notice } from "./ui";

/** In the static demo, show controls that need the API but keep them disabled. */
export function DemoLock({ children }: { children: ReactNode }) {
  if (!DEMO) return <>{children}</>;
  return (
    <>
      <Notice title="These controls are locked in the demo">
        The results are precomputed.{" "}
        <a href={RUN_URL} target="_blank" rel="noreferrer">
          Run StatDash yourself
        </a>{" "}
        to change them or use your own data.
      </Notice>
      <fieldset className="demo-lock" disabled>
        {children}
      </fieldset>
    </>
  );
}
