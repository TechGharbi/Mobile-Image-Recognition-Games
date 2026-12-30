import 'package:flutter_test/flutter_test.dart';
import 'package:flutter/material.dart';

import 'package:image_games/main.dart';

void main() {
  testWidgets('MyApp displays the application', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(
      MyApp(
        authStateChanges: Stream.value(null),
      ),
    );

    expect(find.byType(MaterialApp), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
