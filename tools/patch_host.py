"""Adds networking, the clock and the API catalog to Blood's iOS adapter."""
p = "host/BloodViewController.m"
s = open(p).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
sub('#import "../mac/ui_abi.h"', '#import "mac/ui_abi.h"')
sub('b:(int32_t)b text:(NSData *)text;\n@end', 'b:(int32_t)b text:(NSData *)text;\n- (void)pump;\n- (void)clock;\n- (void)redraw;\n@end')
sub('blood_last_trap_msg()); return; }\n    }', '''blood_last_trap_msg()); return; }
        NSData *catalog = [NSData dataWithContentsOfURL:[NSBundle.mainBundle URLForResource:@"catalog" withExtension:@"tsv"]];
        orchard_library(_handle, catalog.bytes, catalog.length);
        [self clock];
        __weak BloodSurface *weak = self;
        [NSTimer scheduledTimerWithTimeInterval:1 repeats:YES block:^(NSTimer *t) {
            if (!weak) { [t invalidate]; return; }
            [weak clock];
            [weak redraw];
        }];
    }''')
sub('''    _editorBytes = requests >> 8;
    _wantsKeyboard = (requests & WantsKeyboard) != 0;
''', '''    // Blood reports the focused field through the accessibility update.
    _editorBytes = 4096;
    _wantsKeyboard = _field != 0;
''')
sub('''    [self syncKeyboard:kind == UI_EV_COMMIT || kind == UI_EV_PREEDIT];
    return YES;
}
''', '''    [self syncKeyboard:kind == UI_EV_COMMIT || kind == UI_EV_PREEDIT];
    [self pump];
    return YES;
}

- (void)redraw {
    [self send:Tick mods:0 a:fixed(_size.width) b:fixed(_size.height) text:nil];
}

- (void)clock {
    NSDateFormatter *f = [NSDateFormatter new];
    f.dateFormat = @"H:mm";
    NSData *time = [[f stringFromDate:NSDate.date] dataUsingEncoding:NSUTF8StringEncoding];
    f.dateFormat = @"EEEE, d MMMM";
    NSData *date = [[f stringFromDate:NSDate.date] dataUsingEncoding:NSUTF8StringEncoding];
    orchard_clock(_handle, time.bytes, time.length, date.bytes, date.length);
}

// Fetches what Blood asked for and opens what the user tapped.
- (void)pump {
    static uint8_t buffer[4096];
    uint64_t n = orchard_link(_handle, buffer, sizeof buffer);
    if (n && n <= sizeof buffer) {
        NSString *link = [[NSString alloc] initWithBytes:buffer length:n encoding:NSUTF8StringEncoding];
        NSURL *url = link ? [NSURL URLWithString:link] : nil;
        if ([url.scheme isEqualToString:@"https"] || [url.scheme isEqualToString:@"http"])
            [UIApplication.sharedApplication openURL:url options:@{} completionHandler:nil];
    }
    uint64_t ticket = 0;
    n = orchard_take(_handle, buffer, sizeof buffer, &ticket);
    if (!n || n > sizeof buffer) return;
    NSString *string = [[NSString alloc] initWithBytes:buffer length:n encoding:NSUTF8StringEncoding];
    NSURL *url = string ? [NSURL URLWithString:string] : nil;
    __weak BloodSurface *weak = self;
    void (^finish)(NSData *, BOOL) = ^(NSData *data, BOOL ok) {
        dispatch_async(dispatch_get_main_queue(), ^{
            BloodSurface *s = weak;
            if (!s) return;
            orchard_deliver(s.handle, ticket, ok, data.bytes, data.length);
            [s redraw];
        });
    };
    if (![url.scheme isEqualToString:@"https"]) { finish(nil, NO); return; }
    NSMutableURLRequest *request = [NSMutableURLRequest requestWithURL:url cachePolicy:NSURLRequestUseProtocolCachePolicy timeoutInterval:15];
    [request setValue:@"OrchardOS/1.0" forHTTPHeaderField:@"User-Agent"];
    [[NSURLSession.sharedSession dataTaskWithRequest:request completionHandler:^(NSData *data, NSURLResponse *response, NSError *error) {
        NSInteger status = [response isKindOfClass:NSHTTPURLResponse.class] ? ((NSHTTPURLResponse *)response).statusCode : 0;
        BOOL ok = !error && status >= 200 && status < 300 && data.length < 2 * 1024 * 1024;
        finish(ok ? data : nil, ok);
    }] resume];
}
''')
sub('- (void)redraw {', '''#if TARGET_OS_SIMULATOR
// Test input for the simulator: ORCHARD_SCRIPT="t:x,y;k:text;e;s:dy;w:seconds".
- (void)replay:(NSArray<NSString *> *)steps {
    if (!steps.count) return;
    NSString *step = steps.firstObject;
    NSString *arg = step.length > 2 ? [step substringFromIndex:2] : @"";
    double wait = 0.5;
    if ([step hasPrefix:@"t:"]) {
        NSArray<NSString *> *xy = [arg componentsSeparatedByString:@","];
        CGPoint at = CGPointMake(xy.firstObject.doubleValue, xy.lastObject.doubleValue);
        // A touch dot, so recordings show where the tap landed.
        UIView *dot = [[UIView alloc] initWithFrame:CGRectMake(at.x - 24, at.y - 24, 48, 48)];
        dot.userInteractionEnabled = NO;
        dot.layer.cornerRadius = 24;
        dot.backgroundColor = [UIColor colorWithWhite:1 alpha:0.45];
        dot.layer.borderColor = [UIColor colorWithWhite:0 alpha:0.2].CGColor;
        dot.layer.borderWidth = 1;
        [self.window addSubview:dot];
        dot.center = [self convertPoint:at toView:nil];
        [UIView animateWithDuration:0.45 animations:^{ dot.alpha = 0; dot.transform = CGAffineTransformMakeScale(1.5, 1.5); } completion:^(BOOL done) { [dot removeFromSuperview]; }];
        [self point:Down at:at];
        [self point:Up at:at];
    } else if ([step hasPrefix:@"k:"]) {
        [self send:UI_EV_COMMIT mods:0 a:0 b:0 text:[arg dataUsingEncoding:NSUTF8StringEncoding]];
        wait = 0.14;
    } else if ([step isEqualToString:@"e"]) {
        [self send:Key mods:0 a:UI_KEY_ENTER b:0 text:nil];
    } else if ([step hasPrefix:@"s:"]) {
        [self point:Move at:CGPointMake(_size.width / 2, _size.height / 2)];
        [self send:Scroll mods:0 a:0 b:fixed(arg.doubleValue) text:nil];
        wait = 0.033;
    } else if ([step hasPrefix:@"w:"]) {
        wait = arg.doubleValue;
    }
    NSArray<NSString *> *rest = [steps subarrayWithRange:NSMakeRange(1, steps.count - 1)];
    __weak BloodSurface *weak = self;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(wait * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{ [weak replay:rest]; });
}
#endif

- (void)redraw {''')
# The script starts once the first frame has been drawn.
sub('        [self clock];\n        __weak', '''        [self clock];
#if TARGET_OS_SIMULATOR
        NSString *script = NSProcessInfo.processInfo.environment[@"ORCHARD_SCRIPT"];
        if (script) {
            __weak BloodSurface *me = self;
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW, NSEC_PER_SEC), dispatch_get_main_queue(), ^{
                [me replay:[script componentsSeparatedByString:@";"]];
            });
        }
#endif
        __weak''')
sub('- (void)redraw;\n@end', '- (void)redraw;\n- (void)point:(uint32_t)kind at:(CGPoint)p;\n- (void)replay:(NSArray<NSString *> *)steps;\n@end')
sub('#import "mac/ui_abi.h"', '#import "mac/ui_abi.h"\n#import "Art.h"')
# Paint the artwork as soon as there is a renderer.
sub('        if (!_renderer) { NSLog(@"Cannot initialize Metal"); return; }\n', '''        if (!_renderer) { NSLog(@"Cannot initialize Metal"); return; }
        static uint8_t names[8192];
        uint64_t length = orchard_icons(names, sizeof names);
        if (length <= sizeof names)
            OrchardUploadArt(_renderer, [[NSString alloc] initWithBytes:names length:length encoding:NSUTF8StringEncoding], size);
''')
# Images are supported: the art above fills the slots Blood names.
sub('    if (nm) NSLog(@"Blood iOS: image uploads unavailable");\n', '')
sub('    [self pump];\n', '''    [self pump];
    self.window.overrideUserInterfaceStyle = orchard_dark(_handle) ? UIUserInterfaceStyleDark : UIUserInterfaceStyleLight;
''')
# Draw edge to edge; Blood pads for the status bar and home indicator itself.
sub('''    UILayoutGuide *safe = self.view.safeAreaLayoutGuide;
    [NSLayoutConstraint activateConstraints:@[''', '''    UIView *safe = self.view;
    self.view.keyboardLayoutGuide.usesBottomSafeArea = NO;
    [NSLayoutConstraint activateConstraints:@[''')
open(p, "w").write(s)
