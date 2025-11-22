#!/usr/bin/env python3
"""
Script to add depression score feature to the HTML template
"""

def add_depression_score_feature():
    html_file = "/Users/sanketgangani/Downloads/comp/Main mp - Copy/templates/modern_chat_enhanced.html"
    
    # Read the current HTML
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # HTML to add for depression score in settings
    depression_html = '''                
                <div class="setting-group">
                    <label>🧠 Depression Analysis:</label>
                    <div class="depression-controls">
                        <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                            <input type="checkbox" id="show-depression-score" style="margin: 0;">
                            Show Depression Score (Advanced)
                        </label>
                        <div id="depression-score-info" style="display: none;"></div>
                    </div>
                </div>
'''
    
    # JavaScript to add for depression score functionality
    depression_js = '''
        // Depression score tracking
        let showDepressionScore = localStorage.getItem('showDepressionScore') === 'true';
        let currentDepressionData = null;
        
        function updateDepressionScoreDisplay() {
            const scoreDisplay = document.getElementById('depression-score-info');
            const checkbox = document.getElementById('show-depression-score');
            
            if (checkbox) checkbox.checked = showDepressionScore;
            
            if (!scoreDisplay) return;
            
            if (showDepressionScore && currentDepressionData) {
                scoreDisplay.style.display = 'block';
                scoreDisplay.innerHTML = `
                    <div style="padding: 0.75rem; background: #f8f9fa; border-radius: 0.5rem; border-left: 4px solid #dc3545; margin-top: 0.5rem;">
                        <div style="display: flex; gap: 1rem; margin-bottom: 0.5rem;">
                            <span style="font-weight: 500;">Current: ${(currentDepressionData.current_score || 0).toFixed(3)}</span>
                            <span style="font-weight: 500;">Average: ${(currentDepressionData.average_score || 0).toFixed(3)}</span>
                            <span style="color: #6b7280;">Messages: ${currentDepressionData.message_count || 0}</span>
                        </div>
                        <small style="color: #6b7280;">Score: 0.0 (no indicators) to 1.0 (high indicators). Not a medical diagnosis.</small>
                    </div>
                `;
            } else {
                scoreDisplay.style.display = 'none';
            }
        }
        
        function fetchDepressionAnalysis() {
            if (!showDepressionScore) return;
            
            fetch('/depression_analysis')
                .then(response => response.json())
                .then(data => {
                    if (data.enabled) {
                        currentDepressionData = data;
                        updateDepressionScoreDisplay();
                    }
                })
                .catch(error => console.error('Error fetching depression analysis:', error));
        }
        
        // Initialize depression score feature
        const depressionCheckbox = document.getElementById('show-depression-score');
        if (depressionCheckbox) {
            depressionCheckbox.addEventListener('change', function() {
                showDepressionScore = this.checked;
                localStorage.setItem('showDepressionScore', showDepressionScore);
                updateDepressionScoreDisplay();
                if (showDepressionScore) {
                    fetchDepressionAnalysis();
                }
            });
        }
        
        // Initialize display
        updateDepressionScoreDisplay();
        if (showDepressionScore) {
            fetchDepressionAnalysis();
        }
'''
    
    # Add depression HTML before modal-actions
    if '<div class="modal-actions">' in content:
        content = content.replace(
            '</div>\n                \n                <div class="modal-actions">',
            f'</div>\n{depression_html}\n                <div class="modal-actions">'
        )
        print("✅ Added depression score HTML to settings modal")
    
    # Add depression JavaScript before closing script tag
    if '    });\n</script>' in content:
        content = content.replace(
            '    });\n</script>',
            f'    }});\n{depression_js}\n</script>'
        )
        print("✅ Added depression score JavaScript functionality")
    
    # Write the updated HTML
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("🎉 Depression score feature added successfully!")
    print("Users can now toggle 'Show Depression Score (Advanced)' in settings")

if __name__ == "__main__":
    add_depression_score_feature()
