import type {Metadata} from "next";
import "./globals.css";
export const metadata:Metadata={title:"ScopeGuard AI | Project brief review",description:"Turn vague project requests into evidence-backed, editable briefs."};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}
