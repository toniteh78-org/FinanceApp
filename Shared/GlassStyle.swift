import SwiftUI

/// 2.62: цветно стъкло — пълен цвят, отблясък отгоре, светъл кант и мека сянка в същия цвят.
struct FinGlassFill<S: Shape>: ViewModifier {
    let col: Color
    let shape: S
    var shadow: Bool = true

    func body(content: Content) -> some View {
        content.background(
            ZStack {
                shape.fill(LinearGradient(colors: [col, col.opacity(0.78)], startPoint: .top, endPoint: .bottom))
                shape.fill(LinearGradient(stops: [.init(color: .white.opacity(0.38), location: 0),
                                                  .init(color: .white.opacity(0), location: 0.46)],
                                          startPoint: .top, endPoint: .bottom))
                shape.stroke(LinearGradient(colors: [.white.opacity(0.62), .white.opacity(0.12)], startPoint: .top, endPoint: .bottom),
                             lineWidth: 1)
            }
            .shadow(color: shadow ? col.opacity(0.45) : .clear, radius: 5, x: 0, y: 3)
        )
    }
}

/// 2.62: прозрачно стъкло като бутоните за отключване; tint оцветява леко стъклото.
struct FinGlassClear<S: Shape>: ViewModifier {
    let tint: Color?
    let shape: S

    func body(content: Content) -> some View {
        content.background(
            ZStack {
                shape.fill(.ultraThinMaterial)
                shape.fill(LinearGradient(colors: [(tint ?? .white).opacity(tint == nil ? 0.16 : 0.32),
                                                   (tint ?? .white).opacity(tint == nil ? 0.05 : 0.10)],
                                          startPoint: .top, endPoint: .bottom))
                shape.fill(LinearGradient(stops: [.init(color: .white.opacity(0.30), location: 0),
                                                  .init(color: .white.opacity(0), location: 0.40)],
                                          startPoint: .top, endPoint: .bottom))
                shape.stroke(LinearGradient(colors: [.white.opacity(0.55), .white.opacity(0.12)], startPoint: .top, endPoint: .bottom),
                             lineWidth: 1)
            }
            .shadow(color: .black.opacity(0.35), radius: 4, x: 0, y: 3)
        )
    }
}

extension View {
    func finGlass(_ col: Color, _ radius: CGFloat, shadow: Bool = true) -> some View {
        modifier(FinGlassFill(col: col, shape: RoundedRectangle(cornerRadius: radius, style: .continuous), shadow: shadow))
    }
    func finGlassCircle(_ col: Color) -> some View { modifier(FinGlassFill(col: col, shape: Circle())) }
    func finGlassCapsule(_ col: Color) -> some View { modifier(FinGlassFill(col: col, shape: Capsule())) }
    func finClearGlassCircle(_ tint: Color?) -> some View { modifier(FinGlassClear(tint: tint, shape: Circle())) }
    func finClearGlass(_ tint: Color?, _ radius: CGFloat) -> some View { modifier(FinGlassClear(tint: tint, shape: RoundedRectangle(cornerRadius: radius, style: .continuous))) }
}

/// 2.62: икона на категория (SF Symbol) — от приложението, иначе по ключа и името
enum CatSym {
    static func of(_ q: QuickCat) -> String {
        if let i = q.ico, !i.isEmpty { return i }
        let k = (q.key + " " + q.name).lowercased()
        if k.contains("food") || k.contains("groc") || k.contains("храна") || k.contains("хранит") { return "cart.fill" }
        if k.contains("fuel") || k.contains("gas") || k.contains("гориво") { return "fuelpump.fill" }
        if k.contains("travel") || k.contains("отпуск") || k.contains("пътув") { return "airplane" }
        if k.contains("car") || k.contains("transport") || k.contains("кола") || k.contains("автомоб") { return "car.fill" }
        if k.contains("cafe") || k.contains("coffee") || k.contains("eat") || k.contains("restaur") || k.contains("навън") || k.contains("кафе") { return "cup.and.saucer.fill" }
        if k.contains("pet") || k.contains("любим") { return "pawprint.fill" }
        if k.contains("rent") || k.contains("home") || k.contains("house") || k.contains("къща") || k.contains("дом") || k.contains("наем") { return "house.fill" }
        if k.contains("gift") || k.contains("подар") { return "gift.fill" }
        if k.contains("health") || k.contains("pharm") || k.contains("med") || k.contains("здрав") || k.contains("аптек") { return "cross.case.fill" }
        if k.contains("insur") || k.contains("застрах") { return "checkmark.shield.fill" }
        if k.contains("phone") || k.contains("телефон") { return "iphone" }
        if k.contains("sub") || k.contains("bill") || k.contains("сметк") || k.contains("ток") { return "bolt.fill" }
        if k.contains("kid") || k.contains("child") || k.contains("дете") || k.contains("деца") { return "figure.and.child.holdinghands" }
        return "tag.fill"
    }
    /// кратко име, за да не се реже („Хранителни стоки“ → „Хранителни“)
    static func short(_ name: String) -> String {
        let t = name.trimmingCharacters(in: .whitespaces)
        if t.count <= 10 { return t }
        return String(t.split(separator: " ").first ?? Substring(t))
    }
}
