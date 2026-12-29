import 'package:flutter/material.dart';

// const violet = Color(0xFF6C2BD9);
// const coral = Color(0xFFFF6B4A); gens kaki :0xFFC9973F
const violet = Color(0xFF7A1F3D);
const coral = Color(0xFFE8C4B8);
const gradient = LinearGradient(
  colors: [violet, coral],
  begin: Alignment.topLeft,
  end: Alignment.bottomRight,
);

final _border = OutlineInputBorder(
  borderRadius: BorderRadius.circular(18),
  borderSide: BorderSide.none,
);

final appTheme = ThemeData(
  colorScheme:
      ColorScheme.fromSeed(seedColor: violet, primary: violet, secondary: coral),
  scaffoldBackgroundColor: const Color(0xFFFFF8F3),
  appBarTheme: const AppBarTheme(
      backgroundColor: Colors.transparent, centerTitle: true),
  inputDecorationTheme: InputDecorationTheme(
      filled: true, fillColor: Colors.white, border: _border),
  filledButtonTheme: FilledButtonThemeData(
    style: FilledButton.styleFrom(
        minimumSize: const Size.fromHeight(54), shape: const StadiumBorder()),
  ),
);
