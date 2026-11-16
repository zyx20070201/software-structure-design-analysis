import Foundation
import PDFKit
import Vision
import AppKit
let url=URL(fileURLWithPath:CommandLine.arguments[1])
let doc=PDFDocument(url:url)!
for i in 0..<doc.pageCount {
 let page=doc.page(at:i)!
 let image=page.thumbnail(of:NSSize(width:1800,height:1100),for:.mediaBox)
 var rect=CGRect(origin:.zero,size:image.size)
 guard let cg=image.cgImage(forProposedRect:&rect,context:nil,hints:nil) else {continue}
 let request=VNRecognizeTextRequest()
 request.recognitionLevel = .accurate
 request.recognitionLanguages=["zh-Hans","en-US"]
 try VNImageRequestHandler(cgImage:cg).perform([request])
 print("===== 第\(i+1)页 =====")
 for item in request.results ?? [] {print(item.topCandidates(1).first?.string ?? "")}
}
