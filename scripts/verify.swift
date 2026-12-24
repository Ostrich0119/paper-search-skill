import Foundation
import PDFKit
guard CommandLine.arguments.count == 3 else {exit(2)}
let url = URL(fileURLWithPath: CommandLine.arguments[1])
guard let pdf = PDFDocument(url:url), pdf.pageCount > 0, !pdf.isLocked else {exit(1)}
let text = pdf.string ?? ""
let match = text.lowercased().contains(CommandLine.arguments[2].lowercased())
print("pages",pdf.pageCount,"characters",text.count,"identifier",match)
if !match {exit(3)}
