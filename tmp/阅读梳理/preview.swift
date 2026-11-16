import Foundation
import PDFKit
import Vision
import AppKit
let url=URL(fileURLWithPath:CommandLine.arguments[1])
let doc=PDFDocument(url:url)!
for i in [0,3,8,12,16,20,23] {
 let page=doc.page(at:i)!
 let image=page.thumbnail(of:NSSize(width:1200,height:750),for:.mediaBox)
 let data=NSBitmapImageRep(data:image.tiffRepresentation!)!.representation(using:.png,properties:[:])!
 try data.write(to:URL(fileURLWithPath:"tmp/阅读梳理/preview-\(i+1).png"))
}
