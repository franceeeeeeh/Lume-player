#import <AppKit/AppKit.h>
void prisma(void *raw, unsigned rgb, int mode) {
    NSWindow *w = (__bridge NSWindow *)raw;
    w.appearance = mode ? [NSAppearance appearanceNamed:mode==1 ? NSAppearanceNameAqua : NSAppearanceNameDarkAqua] : nil;
    w.titlebarAppearsTransparent = YES;
    NSColor *accent = [NSColor colorWithSRGBRed:(rgb>>16)/255.0 green:((rgb>>8)&255)/255.0 blue:(rgb&255)/255.0 alpha:1];
    NSImage *icon = [NSImage imageWithSize:NSMakeSize(512,512) flipped:YES drawingHandler:^BOOL(NSRect dst) {
        NSAffineTransform *t = [NSAffineTransform transform];
        [t translateXBy:38.4 yBy:38.4]; [t scaleBy:512.0*0.85/40]; [t concat];
        [accent setFill];
        [[NSBezierPath bezierPathWithRoundedRect:NSMakeRect(1,1,38,38) xRadius:9 yRadius:9] fill];
        CGFloat xy[]={6,29,17,8,26,8,15,29,19,29,27,14,35,29,27,33};
        [((rgb>>16)*.299+((rgb>>8)&255)*.587+(rgb&255)*.114>170 ? NSColor.blackColor : NSColor.whiteColor) setFill];
        for(int i=0;i<16;i+=8) {
            NSBezierPath *p=[NSBezierPath bezierPath];
            [p moveToPoint:NSMakePoint(xy[i],xy[i+1])];
            for(int k=i+2;k<i+8;k+=2) [p lineToPoint:NSMakePoint(xy[k],xy[k+1])];
            [p closePath]; [p fill];
        }
        return YES;
    }];
    NSApp.applicationIconImage=icon;
}
