import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:convert';
import '../models/note.dart';
import '../services/api_service.dart';

class NotesProvider with ChangeNotifier {
  List<Note> _notes = [];
  bool _isLoading = false;
  String _error = '';

  List<Note> get notes => _notes;
  bool get isLoading => _isLoading;
  String get error => _error;

  Future<void> fetchNotes() async {
    _isLoading = true;
    _error = '';
    notifyListeners();

    try {
      _notes = await ApiService.fetchNotes();
      await _saveNotesLocally();
    } catch (e) {
      _error = e.toString();
      await _loadNotesLocally();
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<void> createNote(String title, String content) async {
    try {
      final newNote = await ApiService.createNote(title, content);
      _notes.insert(0, newNote);
      await _saveNotesLocally();
      notifyListeners();
    } catch (e) {
      _error = e.toString();
      notifyListeners();
    }
  }

  Future<void> updateNote(int id, String title, String content) async {
    try {
      final updatedNote = await ApiService.updateNote(id, title, content);
      final index = _notes.indexWhere((note) => note.id == id);
      if (index != -1) {
        _notes[index] = updatedNote;
        await _saveNotesLocally();
        notifyListeners();
      }
    } catch (e) {
      _error = e.toString();
      notifyListeners();
    }
  }

  Future<void> deleteNote(int id) async {
    try {
      await ApiService.deleteNote(id);
      _notes.removeWhere((note) => note.id == id);
      await _saveNotesLocally();
      notifyListeners();
    } catch (e) {
      _error = e.toString();
      notifyListeners();
    }
  }

  Future<void> _saveNotesLocally() async {
    final prefs = await SharedPreferences.getInstance();
    final notesJson = _notes.map((note) => {
      'id': note.id,
      'title': note.title,
      'content': note.content,
      'created_at': note.createdAt,
      'updated_at': note.updatedAt,
    }).toList();
    await prefs.setString('notes', json.encode(notesJson));
  }

  Future<void> _loadNotesLocally() async {
    final prefs = await SharedPreferences.getInstance();
    final notesString = prefs.getString('notes');
    if (notesString != null) {
      final List<dynamic> notesJson = json.decode(notesString);
      _notes = notesJson.map((json) => Note.fromJson(json)).toList();
    }
  }
}
