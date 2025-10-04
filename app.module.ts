
HttpClientModule
// src/app/issue/issue.service.ts
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
// ... define your Issue interface here (optional but recommended)

@Injectable({ providedIn: 'root' })
export class IssueService {
  private apiUrl = 'http://localhost:5000/issues'; // MUST match your Flask port

  constructor(private http: HttpClient) {}

  getIssues(params: any): Observable<any> {
    let httpParams = new HttpParams();

    // Dynamically build parameters for search, filter, sort, and pagination
    Object.keys(params).forEach(key => {
      if (params[key]) {
        httpParams = httpParams.set(key, params[key]);
      }
    });

    // The request hits: http://localhost:5000/issues?page=...&pageSize=...
    return this.http.get(this.apiUrl, { params: httpParams });
  }

  // Add getIssueById, createIssue, and updateIssue methods similarly...
}

