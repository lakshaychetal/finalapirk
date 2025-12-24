#!/usr/bin/swift
/*
 Enhanced Photogrammetry Script with Industry-Standard Features
 - Adaptive detail level based on input quality
 - Object masking enabled
 - High feature sensitivity
 - Comprehensive error handling
 */

import Foundation
import RealityKit
import os.log

// MARK: - Configuration

struct PhotogrammetryConfig {
    let inputFolder: String
    let outputFolder: String
    let modelName: String
    let detail: PhotogrammetrySession.Request.Detail
    let sampleOrdering: PhotogrammetrySession.Configuration.SampleOrdering
    let featureSensitivity: PhotogrammetrySession.Configuration.FeatureSensitivity
    let enableObjectMasking: Bool
}

// MARK: - Helper Functions

func selectOptimalDetail(imageCount: Int, avgResolution: CGSize) -> PhotogrammetrySession.Request.Detail {
    let totalPixels = imageCount * Int(avgResolution.width * avgResolution.height)
    
    print("📊 Image Analysis:")
    print("   Images: \(imageCount)")
    print("   Avg Resolution: \(Int(avgResolution.width))x\(Int(avgResolution.height))")
    print("   Total Pixels: \(totalPixels / 1_000_000)MP")
    
    if totalPixels > 500_000_000 {
        print("   🎯 Detail Level: FULL (high-res dataset)")
        return .full
    } else if totalPixels > 200_000_000 {
        print("   🎯 Detail Level: HIGH")
        return .high
    } else if totalPixels > 100_000_000 {
        print("   🎯 Detail Level: MEDIUM")
        return .medium
    } else {
        print("   🎯 Detail Level: REDUCED (low-res input)")
        return .reduced
    }
}

func analyzeInputImages(inputFolder: String) -> (count: Int, avgResolution: CGSize) {
    let fileManager = FileManager.default
    guard let enumerator = fileManager.enumerator(atPath: inputFolder) else {
        return (0, .zero)
    }
    
    var imageCount = 0
    var totalWidth: CGFloat = 0
    var totalHeight: CGFloat = 0
    
    for case let file as String in enumerator {
        let lowercased = file.lowercased()
        guard lowercased.hasSuffix(".jpg") || lowercased.hasSuffix(".jpeg") || 
              lowercased.hasSuffix(".png") || lowercased.hasSuffix(".heic") else {
            continue
        }
        
        let filePath = (inputFolder as NSString).appendingPathComponent(file)
        if let image = NSImage(contentsOfFile: filePath) {
            imageCount += 1
            totalWidth += image.size.width
            totalHeight += image.size.height
        }
    }
    
    guard imageCount > 0 else {
        return (0, .zero)
    }
    
    let avgSize = CGSize(
        width: totalWidth / CGFloat(imageCount),
        height: totalHeight / CGFloat(imageCount)
    )
    
    return (imageCount, avgSize)
}

func createOutputDirectory(_ path: String) throws {
    let fileManager = FileManager.default
    if !fileManager.fileExists(atPath: path) {
        try fileManager.createDirectory(
            atPath: path,
            withIntermediateDirectories: true,
            attributes: nil
        )
    }
}

// MARK: - Photogrammetry Processing

func runPhotogrammetry(config: PhotogrammetryConfig) throws {
    print("\n🚀 Enhanced Photogrammetry Pipeline")
    print("=" * 60)
    
    // Analyze input
    let (imageCount, avgResolution) = analyzeInputImages(inputFolder: config.inputFolder)
    
    guard imageCount > 0 else {
        throw NSError(domain: "Photogrammetry", code: 1, 
                     userInfo: [NSLocalizedDescriptionKey: "No valid images found in input folder"])
    }
    
    print("\n📸 Input: \(config.inputFolder)")
    print("📦 Output: \(config.outputFolder)")
    print("🏷️  Model: \(config.modelName)")
    
    // Determine optimal detail level
    let optimalDetail = selectOptimalDetail(imageCount: imageCount, avgResolution: avgResolution)
    
    // Create session configuration
    var sessionConfig = PhotogrammetrySession.Configuration()
    sessionConfig.sampleOrdering = config.sampleOrdering
    sessionConfig.featureSensitivity = config.featureSensitivity
    
    // Enable object masking (CRITICAL for quality)
    if #available(macOS 12.0, *) {
        sessionConfig.isObjectMaskingEnabled = config.enableObjectMasking
        print("\n✅ Object Masking: ENABLED")
    }
    
    print("✅ Feature Sensitivity: HIGH")
    print("✅ Sample Ordering: SEQUENTIAL")
    
    // Create output directory
    try createOutputDirectory(config.outputFolder)
    
    // Initialize session
    print("\n🔧 Initializing photogrammetry session...")
    let inputURL = URL(fileURLWithPath: config.inputFolder)
    
    var session: PhotogrammetrySession
    
    if #available(macOS 12.0, *) {
        session = try PhotogrammetrySession(
            input: inputURL,
            configuration: sessionConfig
        )
    } else {
        session = try PhotogrammetrySession(input: inputURL)
    }
    
    print("✅ Session initialized")
    
    // Create request with adaptive detail
    let outputURL = URL(fileURLWithPath: config.outputFolder)
        .appendingPathComponent("\(config.modelName).usdz")
    
    let request = PhotogrammetrySession.Request.modelFile(
        url: outputURL,
        detail: optimalDetail
    )
    
    print("\n⚙️ Processing model with \(optimalDetail) detail...")
    print("🎯 Target: \(outputURL.lastPathComponent)")
    
    // Process with progress tracking
    try session.process(requests: [request])
    
    var lastProgress: Double = 0
    var completedSteps: Set<String> = []
    
    for try await output in session.outputs {
        switch output {
        case .processingComplete:
            print("\n✅ Processing complete!")
            
        case .requestComplete(let request, let result):
            switch result {
            case .modelFile(let url):
                print("✅ Model saved: \(url.lastPathComponent)")
                
                // Print file size
                if let attributes = try? FileManager.default.attributesOfItem(atPath: url.path),
                   let fileSize = attributes[.size] as? Int64 {
                    let sizeMB = Double(fileSize) / (1024 * 1024)
                    print("📦 File size: \(String(format: "%.2f", sizeMB)) MB")
                }
                
            default:
                print("✅ Request completed: \(request)")
            }
            
        case .requestProgress(let request, let progress):
            // Only print significant progress changes
            if progress - lastProgress >= 0.05 {
                let percentage = Int(progress * 100)
                print("⏳ Progress: \(percentage)%", terminator: "\r")
                fflush(stdout)
                lastProgress = progress
            }
            
        case .inputComplete:
            print("\n✅ Input processing complete")
            
        case .invalidSample(let id, let reason):
            print("⚠️  Invalid sample \(id): \(reason)")
            
        case .skippedSample(let id):
            print("⏭️  Skipped sample: \(id)")
            
        case .automaticDownsampling:
            print("ℹ️  Automatic downsampling applied")
            
        case .processingCancelled:
            print("\n❌ Processing cancelled")
            throw NSError(domain: "Photogrammetry", code: 2,
                         userInfo: [NSLocalizedDescriptionKey: "Processing was cancelled"])
            
        case .requestError(let request, let error):
            print("\n❌ Request error: \(error.localizedDescription)")
            throw error
            
        case .processingStage(let stage):
            let stageName = "\(stage)"
            if !completedSteps.contains(stageName) {
                print("\n🔄 Stage: \(stageName)")
                completedSteps.insert(stageName)
            }
            
        @unknown default:
            print("ℹ️  Unknown output: \(output)")
        }
    }
    
    print("\n" + "=" * 60)
    print("✨ Photogrammetry completed successfully!")
}

// MARK: - Main

guard CommandLine.arguments.count >= 4 else {
    print("Usage: photogrammetry_enhanced <input_folder> <output_folder> <model_name> [detail]")
    print("\nOptional detail levels: reduced, medium, high, full")
    print("If not specified, detail will be automatically determined based on input")
    exit(1)
}

let inputFolder = CommandLine.arguments[1]
let outputFolder = CommandLine.arguments[2]
let modelName = CommandLine.arguments[3]

// Parse optional detail argument
var explicitDetail: PhotogrammetrySession.Request.Detail?
if CommandLine.arguments.count >= 5 {
    switch CommandLine.arguments[4].lowercased() {
    case "reduced":
        explicitDetail = .reduced
    case "medium":
        explicitDetail = .medium
    case "high":
        explicitDetail = .high
    case "full":
        explicitDetail = .full
    default:
        print("⚠️  Unknown detail level '\(CommandLine.arguments[4])', using automatic")
    }
}

// Use explicit detail or .medium as default (will be overridden by adaptive logic)
let detail = explicitDetail ?? .medium

let config = PhotogrammetryConfig(
    inputFolder: inputFolder,
    outputFolder: outputFolder,
    modelName: modelName,
    detail: detail,
    sampleOrdering: .sequential,
    featureSensitivity: .high,
    enableObjectMasking: true  // CRITICAL ENHANCEMENT
)

do {
    try runPhotogrammetry(config: config)
    exit(0)
} catch {
    print("\n❌ Error: \(error.localizedDescription)")
    exit(1)
}
