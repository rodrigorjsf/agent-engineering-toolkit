import init, { checksum } from "shared-lib";

export default function Page() {
  return <main>{typeof init === "function" ? checksum("home") : null}</main>;
}
