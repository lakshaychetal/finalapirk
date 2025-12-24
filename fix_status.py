#!/usr/bin/env python3
import sys

# Read the file
with open('templates/status.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the problematic section
old_section = '''                        link.innerHTML = `
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span>📦 ${sizeLabel}</span>
                                <span style="opacity: 0.8; font-size: 0.9rem;">Download</span>
                            </div>
                        `;
                        downloadLinks.appendChild(link);
                    });
                }
                
                // Add confetti effect'''

new_section = '''                        // Get file type and label
                        let icon = '📦';
                        let sizeLabel = 'Base Model';
                        let fileType = 'USDZ';
                        
                        if (file.endsWith('.glb')) {
                            icon = '🎨';
                            sizeLabel = 'GLB - Universal 3D Format';
                            fileType = 'GLB';
                            glbFile = file;
                        } else if (file.includes('2MB')) {
                            sizeLabel = '2MB - Mobile Optimized';
                        } else if (file.includes('2.5MB')) {
                            sizeLabel = '2.5MB - Balanced Quality';
                        } else if (file.includes('3MB')) {
                            sizeLabel = '3MB - High Quality';
                        } else if (file.includes('3.5MB')) {
                            sizeLabel = '3.5MB - Maximum Quality';
                        }
                        
                        link.innerHTML = `
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span>${icon} ${sizeLabel}</span>
                                <span style="opacity: 0.8; font-size: 0.9rem;">${fileType}</span>
                            </div>
                        `;
                        downloadLinks.appendChild(link);
                    });
                    
                    // Show GLB preview if available
                    if (glbFile) {
                        const preview = document.getElementById('glbPreview');
                        const modelViewer = document.getElementById('modelViewer');
                        preview.style.display = 'block';
                        modelViewer.setAttribute('src', `/api/download/${jobId}/${glbFile}`);
                    }
                }
                
                // Add confetti effect'''

# Also need to add glbFile variable declaration
old_files_section = '''                // Show download links with animation
                const downloadLinks = document.getElementById('downloadLinks');
                downloadLinks.innerHTML = '';
                
                if (job.output_files && job.output_files.length > 0) {'''

new_files_section = '''                // Show download links with animation
                const downloadLinks = document.getElementById('downloadLinks');
                downloadLinks.innerHTML = '';
                
                let glbFile = null;
                
                if (job.output_files && job.output_files.length > 0) {'''

content = content.replace(old_files_section, new_files_section)
content = content.replace(old_section, new_section)

# Write back
with open('templates/status.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ File updated successfully!")
