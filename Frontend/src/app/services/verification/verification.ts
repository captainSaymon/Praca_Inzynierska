import { inject, Injectable, PLATFORM_ID } from "@angular/core";
import { isPlatformBrowser } from "@angular/common";

const VERIFICATION_ID = 'verification_id';

@Injectable({ providedIn: 'root'})
export class VerificationIdLocalStorageServis {
    private readonly platform = inject(PLATFORM_ID)
    private readonly browser = isPlatformBrowser(this.platform)

    save(verifiactionId: string) {
        if (!this.browser)
            return;
        localStorage.setItem(VERIFICATION_ID, verifiactionId);
    }

    get() {
        if (!this.browser)
            return null;
        return localStorage.getItem(VERIFICATION_ID)
    }

    clear() {
        if (!this.browser)
            return;
        localStorage.removeItem(VERIFICATION_ID);
    }
}