#import "Art.h"

static UIColor *RGB(unsigned hex, CGFloat a) {
    return [UIColor colorWithRed:((hex >> 16) & 255) / 255.0 green:((hex >> 8) & 255) / 255.0 blue:(hex & 255) / 255.0 alpha:a];
}

static UIColor *Shade(UIColor *c, CGFloat t) { // t > 0 lightens, t < 0 darkens
    CGFloat r, g, b, a, to = t > 0 ? 1 : 0, k = fabs(t);
    [c getRed:&r green:&g blue:&b alpha:&a];
    return [UIColor colorWithRed:r + (to - r) * k green:g + (to - g) * k blue:b + (to - b) * k alpha:a];
}

static void Fill(CGContextRef c, UIBezierPath *path, UIColor *top, UIColor *bottom) {
    CGContextSaveGState(c);
    [path addClip];
    CGColorSpaceRef space = CGColorSpaceCreateDeviceRGB();
    NSArray *colors = @[(id)top.CGColor, (id)bottom.CGColor];
    CGGradientRef g = CGGradientCreateWithColors(space, (__bridge CFArrayRef)colors, NULL);
    CGRect r = path.bounds;
    CGContextDrawLinearGradient(c, g, CGPointMake(CGRectGetMidX(r), r.origin.y), CGPointMake(CGRectGetMidX(r), CGRectGetMaxY(r)), 0);
    CGGradientRelease(g);
    CGColorSpaceRelease(space);
    CGContextRestoreGState(c);
}

static void Glow(CGContextRef c, CGPoint at, CGFloat radius, UIColor *inner, UIColor *outer) {
    CGColorSpaceRef space = CGColorSpaceCreateDeviceRGB();
    NSArray *colors = @[(id)inner.CGColor, (id)outer.CGColor];
    CGGradientRef g = CGGradientCreateWithColors(space, (__bridge CFArrayRef)colors, NULL);
    CGContextDrawRadialGradient(c, g, at, 0, at, radius, 0);
    CGGradientRelease(g);
    CGColorSpaceRelease(space);
}

static void Shadow(CGContextRef c, CGFloat dy, CGFloat blur, CGFloat alpha) {
    CGContextSetShadowWithColor(c, CGSizeMake(0, dy), blur, RGB(0, alpha).CGColor);
}

// A shape with thickness: stacked dark slices under a lit face, floating on a soft shadow.
static void Solid(CGContextRef c, UIBezierPath *path, UIColor *top, UIColor *bottom, int depth) {
    CGContextSaveGState(c);
    Shadow(c, depth + 6, 12, 0.35);
    CGContextBeginTransparencyLayer(c, NULL);
    for (int i = depth; i > 0; i--) {
        UIBezierPath *slice = [path copy];
        [slice applyTransform:CGAffineTransformMakeTranslation(0, i)];
        [Shade(bottom, -0.28) setFill];
        [slice fill];
    }
    Fill(c, path, top, bottom);
    CGContextEndTransparencyLayer(c);
    CGContextRestoreGState(c);
}

static void Ball(CGContextRef c, CGRect r, UIColor *base) {
    CGContextSaveGState(c);
    Shadow(c, 8, 12, 0.35);
    [base setFill];
    CGContextFillEllipseInRect(c, r);
    CGContextRestoreGState(c);
    CGContextSaveGState(c);
    CGContextAddEllipseInRect(c, r);
    CGContextClip(c);
    CGContextDrawRadialGradient(c, (__bridge CGGradientRef)CFBridgingRelease(CGGradientCreateWithColors(NULL,
        (__bridge CFArrayRef)@[(id)Shade(base, 0.6).CGColor, (id)base.CGColor, (id)Shade(base, -0.35).CGColor], NULL)),
        CGPointMake(r.origin.x + r.size.width * 0.34, r.origin.y + r.size.height * 0.3), 0,
        CGPointMake(CGRectGetMidX(r), CGRectGetMidY(r)), r.size.width * 0.62, kCGGradientDrawsAfterEndLocation);
    CGContextRestoreGState(c);
}

// A system symbol, raised from the tile.
static void Symbol(CGContextRef c, NSString *name, CGPoint mid, CGFloat size, UIColor *face, UIColor *side, int depth) {
    UIImageSymbolConfiguration *config = [UIImageSymbolConfiguration configurationWithPointSize:size weight:UIImageSymbolWeightBold];
    UIImage *base = [UIImage systemImageNamed:name withConfiguration:config];
    if (!base) return;
    CGFloat k = MIN(1.0, size * 1.25 / MAX(base.size.width, base.size.height));
    CGSize s = CGSizeMake(base.size.width * k, base.size.height * k);
    CGRect r = CGRectMake(mid.x - s.width / 2, mid.y - s.height / 2, s.width, s.height);
    CGContextSaveGState(c);
    Shadow(c, depth + 5, 9, 0.32);
    CGContextBeginTransparencyLayer(c, NULL);
    for (int i = depth; i > 0; i--)
        [[base imageWithTintColor:side renderingMode:UIImageRenderingModeAlwaysOriginal] drawInRect:CGRectOffset(r, 0, i)];
    [[base imageWithTintColor:face renderingMode:UIImageRenderingModeAlwaysOriginal] drawInRect:r];
    CGContextEndTransparencyLayer(c);
    CGContextRestoreGState(c);
}

static UIBezierPath *Round(CGFloat x, CGFloat y, CGFloat w, CGFloat h, CGFloat radius) {
    return [UIBezierPath bezierPathWithRoundedRect:CGRectMake(x, y, w, h) cornerRadius:radius];
}

// Scenes for the best-known apps; returns NO when the symbol should be used instead.
static BOOL Scene(CGContextRef c, NSString *name, UIColor *color) {
    if ([name isEqualToString:@"Weather"]) {
        Ball(c, CGRectMake(78, 30, 82, 82), RGB(0xFFC21A, 1));
        UIBezierPath *cloud = [UIBezierPath bezierPath];
        cloud.usesEvenOddFillRule = NO;
        [cloud appendPath:[UIBezierPath bezierPathWithOvalInRect:CGRectMake(36, 88, 70, 70)]];
        [cloud appendPath:[UIBezierPath bezierPathWithOvalInRect:CGRectMake(74, 68, 80, 80)]];
        [cloud appendPath:Round(32, 104, 152, 54, 27)];
        Solid(c, cloud, RGB(0xFFFFFF, 1), RGB(0xC9DCF5, 1), 7);
        return YES;
    }
    if ([name isEqualToString:@"Currency"] || [name isEqualToString:@"Crypto"]) {
        BOOL crypto = [name isEqualToString:@"Crypto"];
        UIColor *gold = RGB(0xF6B52E, 1);
        for (int i = 0; i < 3; i++)
            Solid(c, [UIBezierPath bezierPathWithOvalInRect:CGRectMake(30, 118 - i * 17, 82, 34)], Shade(gold, 0.35), gold, 9);
        Solid(c, [UIBezierPath bezierPathWithOvalInRect:CGRectMake(78, 42, 108, 108)], Shade(gold, 0.5), gold, 10);
        Fill(c, [UIBezierPath bezierPathWithOvalInRect:CGRectMake(91, 55, 82, 82)], Shade(gold, -0.12), Shade(gold, 0.25));
        Symbol(c, crypto ? @"bitcoinsign" : @"dollarsign", CGPointMake(132, 96), 48, RGB(0xFFF7DC, 1), RGB(0xA8700F, 1), 4);
        return YES;
    }
    if ([name isEqualToString:@"Books"]) {
        unsigned covers[] = {0x2E86DE, 0x27AE60, 0xE74C3C};
        for (int i = 0; i < 3; i++) {
            CGFloat y = 128 - i * 36, x = 34 + (i == 1 ? 14 : 0);
            Solid(c, Round(x, y, 138, 26, 7), Shade(RGB(covers[i], 1), 0.25), RGB(covers[i], 1), 9);
            Fill(c, Round(x + 112, y + 5, 22, 17, 3), RGB(0xFFF8E7, 1), RGB(0xE8DCC0, 1));
        }
        return YES;
    }
    if ([name isEqualToString:@"Space"]) {
        for (int i = 0; i < 26; i++) {
            [RGB(0xFFFFFF, 0.3 + (i % 5) * 0.14) setFill];
            CGContextFillEllipseInRect(c, CGRectMake(24 + (i * 67) % 166, 24 + (i * 41) % 166, 2 + i % 3, 2 + i % 3));
        }
        CGRect ring = CGRectMake(24, 88, 168, 46);
        CGContextSaveGState(c);
        CGContextSetStrokeColorWithColor(c, RGB(0xFFD9A0, 0.95).CGColor);
        CGContextSetLineWidth(c, 9);
        CGContextStrokeEllipseInRect(c, ring);
        CGContextRestoreGState(c);
        Ball(c, CGRectMake(60, 58, 96, 96), RGB(0xE87A4B, 1));
        CGContextSaveGState(c);
        CGContextClipToRect(c, CGRectMake(0, 111, 216, 100));
        CGContextSetStrokeColorWithColor(c, RGB(0xFFD9A0, 1).CGColor);
        CGContextSetLineWidth(c, 9);
        CGContextStrokeEllipseInRect(c, ring);
        CGContextRestoreGState(c);
        return YES;
    }
    if ([name isEqualToString:@"Calculator"]) {
        Fill(c, Round(40, 34, 136, 38, 10), RGB(0x11131A, 1), RGB(0x2A2F3A, 1));
        for (int i = 0; i < 9; i++) {
            BOOL accent = i % 3 == 2;
            UIColor *key = accent ? RGB(0xFF9F0A, 1) : RGB(0xD9DCE3, 1);
            Solid(c, Round(40 + (i % 3) * 49, 84 + (i / 3) * 35, 38, 24, 8), Shade(key, 0.35), key, 5);
        }
        return YES;
    }
    if ([name isEqualToString:@"Notes"]) {
        Solid(c, Round(44, 36, 128, 144, 16), RGB(0xFFFFFF, 1), RGB(0xEDEAE0, 1), 8);
        Fill(c, [UIBezierPath bezierPathWithRoundedRect:CGRectMake(44, 36, 128, 34) byRoundingCorners:UIRectCornerTopLeft | UIRectCornerTopRight cornerRadii:CGSizeMake(16, 16)], RGB(0xFFD84D, 1), RGB(0xF5B301, 1));
        for (int i = 0; i < 5; i++) [RGB(0x9AA0AA, 0.75) setFill], CGContextFillRect(c, CGRectMake(60, 88 + i * 17, i == 4 ? 54 : 96, 5));
        return YES;
    }
    if ([name isEqualToString:@"Settings"]) {
        Symbol(c, @"gearshape.fill", CGPointMake(108, 106), 118, RGB(0xE9ECF2, 1), RGB(0x565B66, 1), 9);
        Ball(c, CGRectMake(86, 84, 44, 44), RGB(0x9AA0AC, 1));
        return YES;
    }
    return NO;
}

static void Icon(CGContextRef c, NSString *name, NSString *symbol, UIColor *color) {
    UIBezierPath *tile = Round(15, 11, 186, 186, 46);
    CGContextSaveGState(c);
    Shadow(c, 7, 13, 0.38);
    [color setFill];
    [tile fill];
    CGContextRestoreGState(c);
    BOOL dark = [name isEqualToString:@"Space"] || [name isEqualToString:@"Calculator"];
    BOOL pale = [name isEqualToString:@"Notes"] || [name isEqualToString:@"Settings"];
    if (dark) Fill(c, tile, RGB(0x3A3F5C, 1), RGB(0x0C0D18, 1));
    else if (pale) Fill(c, tile, RGB(0xC9CED8, 1), RGB(0x747A87, 1));
    else Fill(c, tile, Shade(color, 0.34), Shade(color, -0.2));
    CGContextSaveGState(c);
    [tile addClip];
    Glow(c, CGPointMake(64, 26), 150, RGB(0xFFFFFF, 0.34), RGB(0xFFFFFF, 0));
    if (!Scene(c, name, color)) Symbol(c, symbol, CGPointMake(108, 101), 86, RGB(0xFFFFFF, 1), Shade(color, -0.4), 7);
    // Glass: a bright lip along the top, a reflection over the upper half.
    UIBezierPath *sheen = [UIBezierPath bezierPathWithOvalInRect:CGRectMake(-30, -78, 276, 160)];
    Fill(c, sheen, RGB(0xFFFFFF, 0.26), RGB(0xFFFFFF, 0.02));
    CGContextRestoreGState(c);
    CGContextSaveGState(c);
    UIBezierPath *rim = Round(16.5, 12.5, 183, 183, 44.5);
    CGContextSetLineWidth(c, 3);
    CGContextAddPath(c, rim.CGPath);
    CGContextReplacePathWithStrokedPath(c);
    CGContextClip(c);
    Fill(c, [UIBezierPath bezierPathWithRect:CGRectMake(0, 0, 216, 216)], RGB(0xFFFFFF, 0.75), RGB(0xFFFFFF, 0.12));
    CGContextRestoreGState(c);
}

// An original wallpaper: soft orbs of colour and two translucent ribbons.
static void Wallpaper(CGContextRef c, CGSize s, BOOL dark) {
    CGRect all = CGRectMake(0, 0, s.width, s.height);
    Fill(c, [UIBezierPath bezierPathWithRect:all], dark ? RGB(0x14143A, 1) : RGB(0xCFE4FF, 1), dark ? RGB(0x07121F, 1) : RGB(0xFFE3EC, 1));
    unsigned night[] = {0x6D4CFF, 0x00B8D4, 0xFF3D81, 0x2563FF};
    unsigned day[] = {0xA78BFA, 0x5EEAD4, 0xFF9BC0, 0xFFD27F};
    CGPoint at[] = {{0.12, 0.16}, {0.95, 0.36}, {0.18, 0.72}, {0.85, 0.94}};
    for (int i = 0; i < 4; i++) {
        UIColor *tone = RGB(dark ? night[i] : day[i], 1);
        Glow(c, CGPointMake(at[i].x * s.width, at[i].y * s.height), s.width * 0.85,
             [tone colorWithAlphaComponent:dark ? 0.75 : 0.85], [tone colorWithAlphaComponent:0]);
    }
    for (int i = 0; i < 2; i++) {
        CGFloat y = s.height * (0.36 + 0.3 * i);
        UIBezierPath *wave = [UIBezierPath bezierPath];
        [wave moveToPoint:CGPointMake(-40, y)];
        [wave addCurveToPoint:CGPointMake(s.width + 40, y + 40) controlPoint1:CGPointMake(s.width * 0.3, y - 190) controlPoint2:CGPointMake(s.width * 0.65, y + 230)];
        [wave addLineToPoint:CGPointMake(s.width + 40, y + 130)];
        [wave addCurveToPoint:CGPointMake(-40, y + 70) controlPoint1:CGPointMake(s.width * 0.6, y + 290) controlPoint2:CGPointMake(s.width * 0.3, y - 100)];
        [wave closePath];
        CGContextSaveGState(c);
        Shadow(c, 18, 40, dark ? 0.35 : 0.12);
        CGContextBeginTransparencyLayer(c, NULL);
        Fill(c, wave, RGB(0xFFFFFF, dark ? 0.2 : 0.55), RGB(0xFFFFFF, dark ? 0.02 : 0.12));
        CGContextEndTransparencyLayer(c);
        CGContextRestoreGState(c);
    }
}

static void Upload(UiMetal *metal, uint32_t number, size_t w, size_t h, void (^draw)(CGContextRef)) {
    NSMutableData *pixels = [NSMutableData dataWithLength:w * h * 4];
    CGColorSpaceRef space = CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    CGContextRef c = CGBitmapContextCreate(pixels.mutableBytes, w, h, 8, w * 4, space, (uint32_t)kCGImageAlphaPremultipliedLast);
    CGColorSpaceRelease(space);
    if (!c) return;
    CGContextTranslateCTM(c, 0, h);
    CGContextScaleCTM(c, 1, -1);
    UIGraphicsPushContext(c);
    draw(c);
    UIGraphicsPopContext();
    CGContextRelease(c);
    // The renderer blends straight alpha.
    uint8_t *p = pixels.mutableBytes;
    for (size_t i = 0; i < w * h; i++, p += 4)
        if (p[3] && p[3] < 255)
            for (int k = 0; k < 3; k++) p[k] = (uint8_t)MIN(255, p[k] * 255 / p[3]);
    if (!ui_metal_upload_image(metal, number, pixels.bytes, pixels.length, (uint32_t)w, (uint32_t)h))
        NSLog(@"Orchard: image %u did not upload", number);
}

void OrchardUploadArt(UiMetal *metal, NSString *icons, CGSize points) {
    size_t w = (size_t)(points.width * 2), h = (size_t)(points.height * 2);
    for (uint32_t i = 0; i < 2; i++)
        Upload(metal, 1 + i, w, h, ^(CGContextRef c) { Wallpaper(c, CGSizeMake(w, h), i == 0); });
    uint32_t n = 10;
    for (NSString *line in [icons componentsSeparatedByString:@"\n"]) {
        NSArray<NSString *> *f = [line componentsSeparatedByString:@"\t"];
        if (f.count < 3) continue;
        unsigned hex = 0;
        [[NSScanner scannerWithString:f[2]] scanHexInt:&hex];
        Upload(metal, n++, 216, 216, ^(CGContextRef c) { Icon(c, f[0], f[1], RGB(hex, 1)); });
    }
}
