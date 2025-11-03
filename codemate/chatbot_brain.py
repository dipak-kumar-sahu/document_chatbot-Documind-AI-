import streamlit as st
from collections import Counter
import re

class RAGPipeline:
    def __init__(self):
        self.knowledge_base = {}
        
    def create_knowledge_base(self, documents_content):
        """Store documents content in knowledge base"""
        try:
            self.knowledge_base = documents_content
            if self.knowledge_base:
                doc_count = len(self.knowledge_base)
                total_chars = sum(len(doc.get('content', '')) for doc in self.knowledge_base.values())
                st.success(f"✅ Successfully loaded {doc_count} document(s) with {total_chars:,} characters")
                return True
            else:
                st.error("❌ No documents in knowledge base")
                return False
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            return False
    
    def extract_keywords(self, text):
        """Extract meaningful keywords from text"""
        # Remove common stop words
        stop_words = {
            'what', 'where', 'when', 'who', 'how', 'why', 'which', 'the', 'is', 'are', 
            'was', 'were', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can',
            'this', 'that', 'these', 'those', 'a', 'an', 'and', 'or', 'but', 'in',
            'on', 'at', 'to', 'for', 'of', 'with', 'from', 'by', 'about', 'as',
            'into', 'through', 'during', 'before', 'after', 'above', 'below',
            'between', 'under', 'again', 'further', 'then', 'once', 'here', 'there',
            'all', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such',
            'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just', 'now'
        }
        
        # Convert to lowercase and split
        words = re.findall(r'\b[a-z]{3,}\b', text.lower())
        
        # Filter out stop words
        keywords = [word for word in words if word not in stop_words]
        
        return keywords
    
    def search_documents(self, question):
        """Search through documents and return relevant content"""
        if not self.knowledge_base:
            return None, []
        
        # Extract keywords from question
        question_keywords = self.extract_keywords(question)
        
        if not question_keywords:
            return None, []
        
        # Search through all documents
        all_matches = []
        
        for doc_id, doc_info in self.knowledge_base.items():
            doc_name = doc_info.get('name', doc_id)
            doc_content = doc_info.get('content', '')
            
            # Split into sentences
            sentences = []
            for sent in re.split(r'[.!?]+', doc_content):
                sent = sent.strip()
                if len(sent) > 20:  # Only meaningful sentences
                    sentences.append(sent)
            
            # Score each sentence based on keyword matches
            for sentence in sentences:
                sentence_lower = sentence.lower()
                
                # Count keyword matches
                match_count = sum(1 for keyword in question_keywords if keyword in sentence_lower)
                
                if match_count > 0:
                    # Calculate relevance score
                    # More keywords matched = higher score
                    score = match_count * 10
                    
                    # Bonus if multiple keywords appear close together
                    if match_count > 1:
                        score += 5
                    
                    # Bonus for longer, more detailed sentences
                    if len(sentence) > 100:
                        score += 2
                    
                    all_matches.append({
                        'doc_name': doc_name,
                        'text': sentence,
                        'score': score,
                        'matches': match_count
                    })
        
        if not all_matches:
            return None, []
        
        # Sort by relevance score
        all_matches.sort(key=lambda x: x['score'], reverse=True)
        
        # Return top 5 most relevant matches
        return all_matches[:5], question_keywords
    
    def format_answer(self, matches, question_keywords):
        """Format the answer from matched content"""
        if not matches:
            return None, False
        
        # Build answer from top matches
        answer_parts = []
        docs_mentioned = set()
        
        for i, match in enumerate(matches[:3], 1):  # Use top 3 matches
            doc_name = match['doc_name']
            text = match['text']
            
            # Add document name if not mentioned yet
            if doc_name not in docs_mentioned:
                answer_parts.append(f"\n📄 **From '{doc_name}':**")
                docs_mentioned.add(doc_name)
            
            # Highlight keywords in the text (optional, for better readability)
            highlighted_text = text
            for keyword in question_keywords:
                # Make keywords bold (case-insensitive)
                pattern = re.compile(re.escape(keyword), re.IGNORECASE)
                highlighted_text = pattern.sub(f"**{keyword}**", highlighted_text)
            
            answer_parts.append(f"{highlighted_text}.")
        
        # Combine all parts
        final_answer = "\n\n".join(answer_parts)
        
        # Add summary at the start
        if len(matches) == 1:
            summary = "I found relevant information in your documents:\n"
        else:
            summary = f"I found {len(matches)} relevant sections in your documents:\n"
        
        return summary + final_answer, True
    
    def query_documents(self, question):
        """Main query function - searches documents intelligently"""
        try:
            if not self.knowledge_base:
                return "❌ No documents loaded in knowledge base. Please upload documents first.", False
            
            # Search through documents
            matches, keywords = self.search_documents(question)
            
            # If no matches found
            if not matches:
                import urllib.parse
                
                # Create search URLs
                encoded_question = urllib.parse.quote(question)
                google_url = f"https://www.google.com/search?q={encoded_question}"
                chatgpt_url = "https://chat.openai.com/"
                wikipedia_url = f"https://en.wikipedia.org/wiki/Special:Search?search={encoded_question}"
                
                return (
                    f"❌ **Content not found in your documents.**\n\n"
                    f"I searched for: {', '.join(keywords) if keywords else 'relevant content'}\n\n"
                    f"💡 **Try these options:**\n"
                    f"- Using different keywords in your question\n"
                    f"- Asking a more general question\n"
                    f"- Checking if the information is actually in your documents\n\n"
                    f"🌐 **Search elsewhere:**\n"
                    f"- 🔍 [Search on Google]({google_url})\n"
                    f"- 💬 [Ask ChatGPT]({chatgpt_url})\n"
                    f"- 📚 [Search Wikipedia]({wikipedia_url})"
                ), False
            
            # Format and return the answer
            answer, found = self.format_answer(matches, keywords)
            
            # Add helpful footer
            if found:
                answer += f"\n\n---\n📊 Found {len(matches)} relevant section(s) across your documents."
            
            return answer, found
            
        except Exception as e:
            st.error(f"🔧 Search error: {str(e)}")
            return f"❌ Error searching documents: {str(e)}", False
    
    def query_general_knowledge(self, question):
        """Response when content not in documents with helpful links"""
        import urllib.parse
        
        # URL encode the question for search links
        encoded_question = urllib.parse.quote(question)
        
        # Create search URLs
        google_url = f"https://www.google.com/search?q={encoded_question}"
        chatgpt_url = "https://chat.openai.com/"
        wikipedia_url = f"https://en.wikipedia.org/wiki/Special:Search?search={encoded_question}"
        
        return (
            f"ℹ️ **This information is not in your uploaded documents.**\n\n"
            f"I can only answer questions based on the documents you've uploaded. "
            f"To get answers about '{question}', try these resources:\n\n"
            f"1. 🔍 [Search on Google]({google_url})\n"
            f"2. 💬 [Ask ChatGPT]({chatgpt_url})\n"
            f"3. 📚 [Search Wikipedia]({wikipedia_url})\n"
            f"4. 📄 Upload relevant documents that contain this information\n\n"
            f"💡 **Tip:** I work best when you ask questions about topics covered in your documents!"
        )