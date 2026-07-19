#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Anonymization System
Protects user privacy by masking PII while preserving analysis capabilities
"""

import re
import json
import hashlib
import logging
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass
import unicodedata

logger = logging.getLogger(__name__)

@dataclass
class AnonymizationConfig:
    """Configuration for anonymization"""
    anonymize_usernames: bool = True
    anonymize_emails: bool = True
    anonymize_phone_numbers: bool = True
    anonymize_urls: bool = False
    anonymize_ips: bool = True
    anonymize_names: bool = False  # More aggressive, may affect analysis
    preserve_structure: bool = True  # Keep @username format but anonymize
    hash_salt: str = "darkwatch_v2_salt"
    replacement_format: str = "[{type}_{hash}]"

class TextAnonymizer:
    """
    Advanced text anonymization system
    Protects privacy while preserving text structure for analysis
    """
    
    def __init__(self, config: AnonymizationConfig = None):
        """Initialize anonymizer with configuration"""
        
        self.config = config or AnonymizationConfig()
        
        # Compiled regex patterns for efficiency
        self.patterns = self._compile_patterns()
        
        # Cache for consistent anonymization
        self.anonymization_cache = {}
        
        # Common names for detection (basic list)
        self.common_names = self._load_common_names()
        
        logger.info("TextAnonymizer initialized")
    
    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """Compile regex patterns for different PII types"""
        
        patterns = {}
        
        # Username patterns (social media handles)
        patterns['username'] = re.compile(
            r'@[a-zA-Z0-9_]{1,15}|'  # Twitter-style @username
            r'u/[a-zA-Z0-9_-]{1,20}|'  # Reddit u/username
            r'/u/[a-zA-Z0-9_-]{1,20}|'  # Reddit /u/username
            r'@[a-zA-Z0-9._-]+(?:\.[a-zA-Z]{2,})?',  # General @handle
            re.IGNORECASE
        )
        
        # Email patterns
        patterns['email'] = re.compile(
            r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b',
            re.IGNORECASE
        )
        
        # Phone number patterns (various formats)
        patterns['phone'] = re.compile(
            r'(?:\+?1[-.\s]?)?'  # Optional country code
            r'(?:\(?[0-9]{3}\)?[-.\s]?)?'  # Area code
            r'[0-9]{3}[-.\s]?[0-9]{4}|'  # US format
            r'\+?[0-9]{1,4}[-.\s]?[0-9]{1,4}[-.\s]?[0-9]{1,4}[-.\s]?[0-9]{1,9}',  # International
            re.IGNORECASE
        )
        
        # URL patterns
        patterns['url'] = re.compile(
            r'https?://[^\s<>"{}|\\^`\[\]]+|'
            r'www\.[^\s<>"{}|\\^`\[\]]+\.[a-zA-Z]{2,}',
            re.IGNORECASE
        )
        
        # IP address patterns
        patterns['ip'] = re.compile(
            r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b|'  # IPv4
            r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b',  # IPv6 (simplified)
            re.IGNORECASE
        )
        
        # Credit card patterns (basic)
        patterns['credit_card'] = re.compile(
            r'\b(?:4[0-9]{12}(?:[0-9]{3})?|'  # Visa
            r'5[1-5][0-9]{14}|'  # MasterCard
            r'3[47][0-9]{13}|'  # American Express
            r'3[0-9]{13}|'  # Diners Club
            r'6(?:011|5[0-9]{2})[0-9]{12})\b'  # Discover
        )
        
        # Social Security Number (US)
        patterns['ssn'] = re.compile(
            r'\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b|'
            r'\b[0-9]{9}\b'
        )
        
        # Names (basic pattern - surnames with titles)
        patterns['name'] = re.compile(
            r'\b(?:Mr|Mrs|Ms|Dr|Prof|Sir|Madam)\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b|'
            r'\b[A-Z][a-z]+\s+(?:Jr|Sr|III|IV)\b',
            re.IGNORECASE
        )
        
        return patterns
    
    def _load_common_names(self) -> Set[str]:
        """Load common names for detection"""
        
        # Basic list of common names (in practice, load from file)
        common_names = {
            'john', 'jane', 'smith', 'johnson', 'williams', 'brown', 'jones',
            'garcia', 'miller', 'davis', 'rodriguez', 'martinez', 'hernandez',
            'lopez', 'gonzalez', 'wilson', 'anderson', 'thomas', 'taylor',
            'moore', 'jackson', 'martin', 'lee', 'perez', 'thompson', 'white',
            'harris', 'sanchez', 'clark', 'ramirez', 'lewis', 'robinson',
            'walker', 'young', 'allen', 'king', 'wright', 'scott', 'torres',
            'nguyen', 'hill', 'flores', 'green', 'adams', 'nelson', 'baker',
            'hall', 'rivera', 'campbell', 'mitchell', 'carter', 'roberts'
        }
        
        return common_names
    
    def anonymize_text(self, text: str, preserve_metadata: bool = True) -> Tuple[str, Dict[str, Any]]:
        """
        Anonymize text while preserving structure
        
        Args:
            text: Input text to anonymize
            preserve_metadata: Whether to return anonymization metadata
            
        Returns:
            Tuple of (anonymized_text, metadata)
        """
        
        if not text:
            return text, {}
        
        anonymized = text
        metadata = {
            'anonymized_items': {},
            'anonymization_count': 0,
            'original_length': len(text),
            'patterns_found': []
        }
        
        # Apply anonymization patterns
        if self.config.anonymize_usernames:
            anonymized, user_meta = self._anonymize_pattern(
                anonymized, 'username', self.patterns['username']
            )
            metadata['anonymized_items']['usernames'] = user_meta
            metadata['anonymization_count'] += len(user_meta)
            if user_meta:
                metadata['patterns_found'].append('username')
        
        if self.config.anonymize_emails:
            anonymized, email_meta = self._anonymize_pattern(
                anonymized, 'email', self.patterns['email']
            )
            metadata['anonymized_items']['emails'] = email_meta
            metadata['anonymization_count'] += len(email_meta)
            if email_meta:
                metadata['patterns_found'].append('email')
        
        if self.config.anonymize_phone_numbers:
            anonymized, phone_meta = self._anonymize_pattern(
                anonymized, 'phone', self.patterns['phone']
            )
            metadata['anonymized_items']['phones'] = phone_meta
            metadata['anonymization_count'] += len(phone_meta)
            if phone_meta:
                metadata['patterns_found'].append('phone')
        
        if self.config.anonymize_urls:
            anonymized, url_meta = self._anonymize_pattern(
                anonymized, 'url', self.patterns['url']
            )
            metadata['anonymized_items']['urls'] = url_meta
            metadata['anonymization_count'] += len(url_meta)
            if url_meta:
                metadata['patterns_found'].append('url')
        
        if self.config.anonymize_ips:
            anonymized, ip_meta = self._anonymize_pattern(
                anonymized, 'ip', self.patterns['ip']
            )
            metadata['anonymized_items']['ips'] = ip_meta
            metadata['anonymization_count'] += len(ip_meta)
            if ip_meta:
                metadata['patterns_found'].append('ip')
        
        # Credit cards and SSNs (always anonymize)
        anonymized, cc_meta = self._anonymize_pattern(
            anonymized, 'credit_card', self.patterns['credit_card']
        )
        metadata['anonymized_items']['credit_cards'] = cc_meta
        metadata['anonymization_count'] += len(cc_meta)
        if cc_meta:
            metadata['patterns_found'].append('credit_card')
        
        anonymized, ssn_meta = self._anonymize_pattern(
            anonymized, 'ssn', self.patterns['ssn']
        )
        metadata['anonymized_items']['ssns'] = ssn_meta
        metadata['anonymization_count'] += len(ssn_meta)
        if ssn_meta:
            metadata['patterns_found'].append('ssn')
        
        if self.config.anonymize_names:
            anonymized, name_meta = self._anonymize_names(anonymized)
            metadata['anonymized_items']['names'] = name_meta
            metadata['anonymization_count'] += len(name_meta)
            if name_meta:
                metadata['patterns_found'].append('name')
        
        metadata['final_length'] = len(anonymized)
        metadata['anonymization_ratio'] = metadata['anonymization_count'] / max(1, len(text.split()))
        
        if not preserve_metadata:
            return anonymized, {}
        
        return anonymized, metadata
    
    def _anonymize_pattern(self, text: str, pattern_type: str, pattern: re.Pattern) -> Tuple[str, List[Dict[str, Any]]]:
        """Anonymize specific pattern in text"""
        
        matches = []
        anonymized = text
        
        for match in pattern.finditer(text):
            original = match.group()
            
            # Generate consistent hash for this item
            item_hash = self._generate_hash(original)
            
            # Create replacement
            if self.config.preserve_structure:
                replacement = self._create_structured_replacement(original, pattern_type, item_hash)
            else:
                replacement = self.config.replacement_format.format(
                    type=pattern_type.upper(),
                    hash=item_hash
                )
            
            # Store metadata
            matches.append({
                'original': original,
                'replacement': replacement,
                'position': match.span(),
                'hash': item_hash
            })
            
            # Replace in text
            anonymized = anonymized.replace(original, replacement)
        
        return anonymized, matches
    
    def _anonymize_names(self, text: str) -> Tuple[str, List[Dict[str, Any]]]:
        """Anonymize potential names in text"""
        
        matches = []
        anonymized = text
        
        # Find potential names using pattern
        for match in self.patterns['name'].finditer(text):
            original = match.group()
            
            # Additional validation for names
            if self._is_likely_name(original):
                item_hash = self._generate_hash(original)
                replacement = f"[NAME_{item_hash}]"
                
                matches.append({
                    'original': original,
                    'replacement': replacement,
                    'position': match.span(),
                    'hash': item_hash
                })
                
                anonymized = anonymized.replace(original, replacement)
        
        return anonymized, matches
    
    def _is_likely_name(self, text: str) -> bool:
        """Check if text is likely a person's name"""
        
        words = text.lower().split()
        
        # Check against common names
        for word in words:
            if word in self.common_names:
                return True
        
        # Check for name patterns
        if len(words) >= 2:
            # First and last name pattern
            if all(word.isalpha() and word[0].isupper() for word in words):
                return True
        
        return False
    
    def _create_structured_replacement(self, original: str, pattern_type: str, item_hash: str) -> str:
        """Create structured replacement that preserves format"""
        
        if pattern_type == 'username':
            if original.startswith('@'):
                return f"@[USER_{item_hash}]"
            elif original.startswith('u/'):
                return f"u/[USER_{item_hash}]"
            elif original.startswith('/u/'):
                return f"/u/[USER_{item_hash}]"
            else:
                return f"[USER_{item_hash}]"
        
        elif pattern_type == 'email':
            # Preserve domain structure
            if '@' in original:
                local, domain = original.split('@', 1)
                return f"[EMAIL_{item_hash}]@{domain}"
            else:
                return f"[EMAIL_{item_hash}]"
        
        elif pattern_type == 'phone':
            # Preserve format structure
            if '-' in original:
                return f"[PHONE_{item_hash}]".replace('_', '-')
            elif '.' in original:
                return f"[PHONE_{item_hash}]".replace('_', '.')
            else:
                return f"[PHONE_{item_hash}]"
        
        elif pattern_type == 'url':
            # Preserve protocol
            if original.startswith('http'):
                return f"https://[URL_{item_hash}].com"
            else:
                return f"[URL_{item_hash}].com"
        
        else:
            return self.config.replacement_format.format(
                type=pattern_type.upper(),
                hash=item_hash
            )
    
    def _generate_hash(self, text: str) -> str:
        """Generate consistent hash for anonymization"""
        
        # Check cache first
        if text in self.anonymization_cache:
            return self.anonymization_cache[text]
        
        # Generate hash
        hash_input = f"{text}{self.config.hash_salt}".encode('utf-8')
        hash_value = hashlib.md5(hash_input).hexdigest()[:8]
        
        # Cache for consistency
        self.anonymization_cache[text] = hash_value
        
        return hash_value
    
    def deanonymize_text(self, anonymized_text: str, metadata: Dict[str, Any]) -> str:
        """
        Reverse anonymization (for authorized access only)
        
        Args:
            anonymized_text: Anonymized text
            metadata: Anonymization metadata
            
        Returns:
            Original text (if possible)
        """
        
        deanonymized = anonymized_text
        
        # Reverse each anonymization
        for pattern_type, items in metadata.get('anonymized_items', {}).items():
            for item in items:
                replacement = item['replacement']
                original = item['original']
                deanonymized = deanonymized.replace(replacement, original)
        
        return deanonymized
    
    def get_anonymization_stats(self) -> Dict[str, Any]:
        """Get anonymization statistics"""
        
        return {
            'cache_size': len(self.anonymization_cache),
            'config': {
                'anonymize_usernames': self.config.anonymize_usernames,
                'anonymize_emails': self.config.anonymize_emails,
                'anonymize_phone_numbers': self.config.anonymize_phone_numbers,
                'anonymize_urls': self.config.anonymize_urls,
                'anonymize_ips': self.config.anonymize_ips,
                'anonymize_names': self.config.anonymize_names,
                'preserve_structure': self.config.preserve_structure
            }
        }
    
    def clear_cache(self):
        """Clear anonymization cache"""
        self.anonymization_cache.clear()
        logger.info("Anonymization cache cleared")
    
    def batch_anonymize(self, texts: List[str]) -> List[Tuple[str, Dict[str, Any]]]:
        """Anonymize multiple texts efficiently"""
        
        results = []
        
        for text in texts:
            anonymized, metadata = self.anonymize_text(text)
            results.append((anonymized, metadata))
        
        return results
    
    def anonymize_json_data(self, data: Dict[str, Any], 
                           text_fields: List[str] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Anonymize text fields in JSON data
        
        Args:
            data: JSON data to anonymize
            text_fields: List of field names to anonymize
            
        Returns:
            Tuple of (anonymized_data, metadata)
        """
        
        if text_fields is None:
            text_fields = ['text', 'content', 'message', 'description', 'title', 'body']
        
        anonymized_data = data.copy()
        all_metadata = {}
        
        for field in text_fields:
            if field in data and isinstance(data[field], str):
                anonymized_text, metadata = self.anonymize_text(data[field])
                anonymized_data[field] = anonymized_text
                all_metadata[field] = metadata
        
        return anonymized_data, all_metadata

# Factory function
def create_anonymizer(anonymize_usernames: bool = True,
                     anonymize_emails: bool = True,
                     anonymize_phone_numbers: bool = True,
                     anonymize_urls: bool = False,
                     anonymize_ips: bool = True,
                     anonymize_names: bool = False,
                     preserve_structure: bool = True) -> TextAnonymizer:
    """
    Create anonymizer with custom configuration
    
    Args:
        anonymize_usernames: Whether to anonymize usernames/handles
        anonymize_emails: Whether to anonymize email addresses
        anonymize_phone_numbers: Whether to anonymize phone numbers
        anonymize_urls: Whether to anonymize URLs
        anonymize_ips: Whether to anonymize IP addresses
        anonymize_names: Whether to anonymize person names
        preserve_structure: Whether to preserve text structure
        
    Returns:
        Configured TextAnonymizer
    """
    
    config = AnonymizationConfig(
        anonymize_usernames=anonymize_usernames,
        anonymize_emails=anonymize_emails,
        anonymize_phone_numbers=anonymize_phone_numbers,
        anonymize_urls=anonymize_urls,
        anonymize_ips=anonymize_ips,
        anonymize_names=anonymize_names,
        preserve_structure=preserve_structure
    )
    
    return TextAnonymizer(config)

# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Text Anonymization Tool")
    parser.add_argument("--text", help="Text to anonymize")
    parser.add_argument("--file", help="File containing text to anonymize")
    parser.add_argument("--output", help="Output file for anonymized text")
    parser.add_argument("--no-usernames", action="store_true", help="Don't anonymize usernames")
    parser.add_argument("--no-emails", action="store_true", help="Don't anonymize emails")
    parser.add_argument("--anonymize-names", action="store_true", help="Anonymize person names")
    parser.add_argument("--stats", action="store_true", help="Show anonymization statistics")
    
    args = parser.parse_args()
    
    # Create anonymizer
    anonymizer = create_anonymizer(
        anonymize_usernames=not args.no_usernames,
        anonymize_emails=not args.no_emails,
        anonymize_names=args.anonymize_names
    )
    
    # Get text to anonymize
    if args.text:
        text = args.text
    elif args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            text = f.read()
    else:
        text = input("Enter text to anonymize: ")
    
    # Anonymize
    anonymized, metadata = anonymizer.anonymize_text(text)
    
    # Output
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(anonymized)
        print(f"Anonymized text saved to {args.output}")
    else:
        print("\nOriginal text:")
        print(text)
        print("\nAnonymized text:")
        print(anonymized)
    
    # Show statistics
    if args.stats or not args.output:
        print(f"\nAnonymization Statistics:")
        print(f"  Items anonymized: {metadata['anonymization_count']}")
        print(f"  Patterns found: {', '.join(metadata['patterns_found'])}")
        print(f"  Original length: {metadata['original_length']}")
        print(f"  Final length: {metadata['final_length']}")
        print(f"  Anonymization ratio: {metadata['anonymization_ratio']:.2%}")
        
        for pattern_type, items in metadata['anonymized_items'].items():
            if items:
                print(f"  {pattern_type}: {len(items)} items")